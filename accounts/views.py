from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import render, redirect
from django.contrib import messages


def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = "client"
            user.save()
            messages.success(request, "Регистрация прошла успешно! Войдите в систему.")
            return redirect("accounts:login")
    else:
        form = UserCreationForm()

    return render(request, "registration/register.html", {"form": form})


def profile(request):
    return render(request, "profile.html")
