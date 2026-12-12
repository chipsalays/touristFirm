from django.shortcuts import render

from catalog.models import Tour, Country


def home(request):
    countries = Country.objects.all()
    tours = Tour.objects.filter(is_active=True).order_by("-created_at")[:8]

    return render(request, "home.html", {
        "countries": countries,
        "tours": tours,
    })
