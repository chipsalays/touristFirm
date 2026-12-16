from django.shortcuts import render, redirect
from django.contrib import messages

from .forms import CustomUserCreationForm


def register(request):
    submitted = False
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = "client"
            user.save()
            messages.success(request, "Регистрация прошла успешно! Войдите в систему.")
            return redirect("accounts:login")
        submitted = True
    else:
        form = CustomUserCreationForm()

    return render(request, "registration/register.html", {"form": form, "submitted": submitted})


def profile(request):
    return render(request, "profile.html")
