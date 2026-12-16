from django.shortcuts import render, redirect
from django.contrib import messages

from catalog.models import Tour, Country, MealType
from core.feedback import FeedbackForm, send_feedback


def home(request):
    countries = Country.objects.all()
    meals = MealType.objects.all()
    tours = Tour.objects.filter(is_active=True).order_by("-created_at")[:8]

    return render(request, "home.html", {
        "countries": countries,
        "meals": meals,
        "tours": tours,
    })


def feedback(request):
    if request.method == "POST":
        form = FeedbackForm(request.POST)
        if form.is_valid():
            send_feedback(form.cleaned_data)
            messages.success(request, "Спасибо! Ваше сообщение отправлено.")
            return redirect("core:home")
    else:
        form = FeedbackForm()

    return render(request, "feedback.html", {"form": form})
