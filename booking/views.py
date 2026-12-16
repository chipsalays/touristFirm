from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.http import FileResponse
from django.core.exceptions import ValidationError
from django.conf import settings
import uuid

from core.decorators import role_required
from catalog.models import Tour
from booking.models import Booking, Payment
from booking.services.status_machine import StatusMachine
from booking.services.notifications import send_status_email


@login_required(login_url="accounts:login")
def booking_create(request, tour_id):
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


@login_required(login_url="accounts:login")
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "booking/my_bookings.html", {"bookings": bookings})


@login_required(login_url="accounts:login")
def booking_detail(request, pk):
    booking = get_object_or_404(Booking, pk=pk)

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


@login_required(login_url="accounts:login")
def booking_cancel(request, pk):
    booking = get_object_or_404(Booking, pk=pk)

    if booking.user != request.user:
        messages.error(request, "Это не ваша бронь")
        return redirect("booking:my_bookings")

    if booking.status not in ("created", "pending"):
        messages.error(request, "Нельзя отменить бронь в статусе '%s'" % booking.get_status_display())
        return redirect("booking:booking_detail", pk=pk)

    StatusMachine.transition(booking, "cancelled", request.user)
    send_status_email(booking)
    messages.success(request, "Бронь отменена")
    return redirect("booking:my_bookings")


@login_required(login_url="accounts:login")
def download_voucher(request, pk):
    booking = get_object_or_404(Booking, pk=pk)

    is_owner = booking.user == request.user
    is_agent = request.user.role in ("agent", "admin")

    if not is_owner and not is_agent:
        return render(request, "403.html", status=403)

    if not booking.voucher:
        messages.error(request, "Ваучер ещё не загружен")
        return redirect("booking:booking_detail", pk=pk)

    return FileResponse(
        booking.voucher.open("rb"),
        as_attachment=True,
        filename=booking.voucher.name.split("/")[-1],
    )


@role_required("agent", "admin")
def upload_voucher(request, pk):
    booking = get_object_or_404(Booking, pk=pk)

    if request.method == "POST":
        voucher = request.FILES.get("voucher")
        if not voucher:
            messages.error(request, "Выберите файл")
        elif not voucher.name.endswith((".pdf", ".docx")):
            messages.error(request, "Разрешены только .pdf и .docx")
        elif voucher.size > 5 * 1024 * 1024:
            messages.error(request, "Размер файла не может превышать 5 МБ")
        else:
            booking.voucher = voucher
            booking.save()
            messages.success(request, "Ваучер загружен")
            return redirect("booking:booking_detail", pk=pk)

    return redirect("booking:booking_detail", pk=pk)


@role_required("agent", "admin")
def agent_bookings(request):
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
    booking = get_object_or_404(Booking, pk=pk)
    to_status = request.POST.get("status")

    try:
        StatusMachine.transition(booking, to_status, request.user)
        send_status_email(booking)
        messages.success(request, "Статус изменён на '%s'" % booking.get_status_display())
    except Exception as e:
        messages.error(request, str(e))

    return redirect("booking:agent_bookings")


@role_required("agent", "admin")
def agent_pay(request, pk):
    booking = get_object_or_404(Booking, pk=pk)

    if booking.status != "confirmed":
        messages.error(request, "Можно оплатить только подтверждённые брони")
        return redirect("booking:agent_bookings")

    try:
        Payment.objects.create(
            booking=booking,
            amount=booking.total_price,
            status="success",
            transaction_id="TXN-" + uuid.uuid4().hex[:8].upper(),
            paid_at=timezone.now(),
        )
        StatusMachine.transition(booking, "paid", request.user)
        send_status_email(booking)
        messages.success(request, "Оплата проведена")
    except Exception as e:
        messages.error(request, str(e))

    return redirect("booking:agent_bookings")


def my_tours(request):
    if not request.user.is_authenticated or request.user.role not in ("agent", "admin"):
        return redirect("core:home")
    tours = Tour.objects.filter(created_by=request.user).order_by("-created_at")
    return render(request, "catalog/my_tours.html", {"tours": tours})
