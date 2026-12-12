from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.conf import settings
import uuid

from core.decorators import role_required
from catalog.models import Tour
from booking.models import Booking, Payment
from booking.services.status_machine import StatusMachine


# =============================================================================
# Бронирование для клиента
# =============================================================================


@login_required
def booking_create(request, tour_id):
    """Создание брони для клиента."""
    tour = get_object_or_404(Tour, pk=tour_id)

    if not tour.is_active:
        messages.error(request, "Этот тур снят с продажи")
        return redirect("catalog:tour_detail", pk=tour.pk)

    if tour.available_to < timezone.now().date():
        messages.error(request, "Тур больше не доступен")
        return redirect("catalog:tour_detail", pk=tour.pk)

    if request.method == "POST":
        booking = Booking.objects.create(
            user=request.user,
            tour=tour,
            total_price=tour.price,
            status="created",
        )
        messages.success(request, "Бронь создана! Статус: создана")
        return redirect("booking:my_bookings")

    return render(request, "booking/booking_form.html", {"tour": tour})


@login_required
def my_bookings(request):
    """Мои брони — список броней текущего клиента."""
    bookings = Booking.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "booking/my_bookings.html", {"bookings": bookings})


@login_required
def booking_detail(request, pk):
    """Детали брони (владелец, агент, админ)."""
    booking = get_object_or_404(Booking, pk=pk)

    # Владелец брони, агент или админ
    is_owner = booking.user == request.user
    is_agent = request.user.role in ("agent", "admin")

    if not is_owner and not is_agent:
        messages.error(request, "Доступ запрещён")
        return redirect("core:home")

    return render(request, "booking/booking_detail.html", {
        "booking": booking,
        "is_owner": is_owner,
        "is_agent": is_agent,
    })


@login_required
def booking_cancel(request, pk):
    """Отмена брони клиентом (только created и pending)."""
    booking = get_object_or_404(Booking, pk=pk)

    if booking.user != request.user:
        messages.error(request, "Это не ваша бронь")
        return redirect("booking:my_bookings")

    if booking.status not in ("created", "pending"):
        messages.error(request, "Нельзя отменить бронь в статусе '%s'" % booking.get_status_display())
        return redirect("booking:booking_detail", pk=pk)

    StatusMachine.transition(booking, "cancelled", request.user)
    messages.success(request, "Бронь отменена")
    return redirect("booking:my_bookings")


# =============================================================================
# Панель агента
# =============================================================================


@role_required("agent", "admin")
def agent_bookings(request):
    """Все брони с фильтром по статусу."""
    status = request.GET.get("status")
    bookings = Booking.objects.all().select_related("user", "tour")

    if status:
        bookings = bookings.filter(status=status)

    return render(request, "booking/agent_booking_list.html", {
        "bookings": bookings,
        "current_status": status,
    })


@role_required("agent", "admin")
def agent_change_status(request, pk):
    """Смена статуса брони через StatusMachine."""
    booking = get_object_or_404(Booking, pk=pk)
    to_status = request.POST.get("status")

    try:
        StatusMachine.transition(booking, to_status, request.user)
        messages.success(request, "Статус изменён на '%s'" % booking.get_status_display())
    except ValidationError as e:
        messages.error(request, str(e))

    return redirect("booking:agent_bookings")


@role_required("agent", "admin")
def agent_pay(request, pk):
    """Имитация оплаты: создаёт Payment и переводит бронь в paid."""
    booking = get_object_or_404(Booking, pk=pk)

    # Проверяем, что бронь в статусе confirmed
    if booking.status != "confirmed":
        messages.error(request, "Можно оплатить только подтверждённые брони")
        return redirect("booking:agent_bookings")

    try:
        # Создаём платёж
        Payment.objects.create(
            booking=booking,
            amount=booking.total_price,
            status="success",
            transaction_id="TXN-" + uuid.uuid4().hex[:8].upper(),
            paid_at=timezone.now(),
        )

        # Переводим бронь в paid
        StatusMachine.transition(booking, "paid", request.user)
        messages.success(request, "Оплата проведена")
    except ValidationError as e:
        messages.error(request, str(e))

    return redirect("booking:agent_bookings")
