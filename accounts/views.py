from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.forms import AuthenticationForm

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


def login_view(request):
    """Явный view для входа с отладкой"""
    if request.user.is_authenticated:
        return redirect("core:home")
    
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        
        # Проверяем что данные пришли
        if not username or not password:
            messages.error(request, "Заполните все поля")
            form = AuthenticationForm(request)
            return render(request, "registration/login.html", {"form": form})
        
        # Аутентификация
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            # Входим
            auth_login(request, user)
            messages.success(request, f"Добро пожаловать, {user.username}!")
            return redirect("core:home")
        else:
            messages.error(request, "Неверный логин или пароль")
    
    form = AuthenticationForm(request)
    return render(request, "registration/login.html", {"form": form})


def profile(request):
    if not request.user.is_authenticated:
        return redirect("accounts:login")
    return render(request, "profile.html")
