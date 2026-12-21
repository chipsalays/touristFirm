from django.db.models import Q
from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.contrib import messages
from django.utils import timezone

from core.decorators import role_required
from .models import Tour, Country, Hotel, MealType
from .forms import TourForm


def tour_list(request):
    tours = Tour.objects.filter(is_active=True)

    country_id = request.GET.get("country")
    meal_id = request.GET.get("meal")
    price_from = request.GET.get("price_from")
    price_to = request.GET.get("price_to")
    search = request.GET.get("search")
    sort_by = request.GET.get("sort", "-created_at")

    # Фильтры
    if country_id:
        tours = tours.filter(country_id=country_id)
    if meal_id:
        tours = tours.filter(meal_type_id=meal_id)
    if price_from:
        tours = tours.filter(price__gte=price_from)
    if price_to:
        tours = tours.filter(price__lte=price_to)
    if search:
        tours = tours.filter(title__icontains=search)

    tours = tours.order_by(sort_by)

    countries = Country.objects.all()
    meals = MealType.objects.all()

    paginator = Paginator(tours, 9)
    page_number = request.GET.get("page", 1)
    page_obj = paginator.get_page(page_number)

    sort_options = {
        "-created_at": "Сначала новые",
        "created_at": "Сначала старые",
        "price": "Цена ↑",
        "-price": "Цена ↓",
    }

    # Определяем выбранные значения для подсветки в форме
    selected_country = None
    selected_meal = None
    if country_id:
        selected_country = int(country_id)
    if meal_id:
        selected_meal = int(meal_id)

    return render(request, "catalog/tour_list.html", {
        "page_obj": page_obj,
        "countries": countries,
        "meals": meals,
        "filters": {
            "country": country_id,
            "meal": meal_id,
            "price_from": price_from,
            "price_to": price_to,
            "search": search,
            "sort": sort_by,
        },
        "sort_options": sort_options,
        "selected_country": selected_country,
        "selected_meal": selected_meal,
    })


def tour_detail(request, pk):
    tour = get_object_or_404(Tour, pk=pk)
    is_agent = request.user.is_authenticated and request.user.role in ("agent", "admin")

    if not tour.is_active and not is_agent:
        return render(request, "404.html", status=404)

    return render(request, "catalog/tour_detail.html", {
        "tour": tour,
        "is_agent": is_agent,
        "today": timezone.now().date(),
    })


@role_required("agent", "admin")
def tour_create(request):
    if request.method == "POST":
        form = TourForm(request.POST, request.FILES)
        if form.is_valid():
            tour = form.save(commit=False)
            tour.created_by = request.user
            tour.save()
            messages.success(request, "Тур успешно создан")
            return redirect("catalog:tour_detail", pk=tour.pk)
    else:
        form = TourForm()

    return render(request, "catalog/tour_form.html", {"form": form, "is_edit": False})


@role_required("agent", "admin")
def tour_edit(request, pk):
    tour = get_object_or_404(Tour, pk=pk)
    if request.method == "POST":
        form = TourForm(request.POST, request.FILES, instance=tour)
        if form.is_valid():
            form.save()
            messages.success(request, "Тур успешно обновлён")
            return redirect("catalog:tour_detail", pk=tour.pk)
    else:
        form = TourForm(instance=tour)

    return render(request, "catalog/tour_form.html", {"form": form, "is_edit": True, "tour": tour})


@role_required("agent", "admin")
def tour_toggle(request, pk):
    tour = get_object_or_404(Tour, pk=pk)
    tour.is_active = not tour.is_active
    tour.save()
    status = "снят с продажи" if not tour.is_active else "возвращён в продажу"
    messages.success(request, f"Тур «{tour.title}» {status}")
    return redirect("catalog:my_tours")


def my_tours(request):
    if not request.user.is_authenticated or request.user.role not in ("agent", "admin"):
        return redirect("core:home")
    tours = Tour.objects.filter(created_by=request.user).order_by("-created_at")
    return render(request, "catalog/my_tours.html", {"tours": tours})
