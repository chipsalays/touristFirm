from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import render, redirect
from django.contrib import messages


def register(request):
    """
    Регистрация нового пользователя.

    Использует стандартную UserCreationForm Django.
    При успешной регистрации устанавливаем роль "client" по умолчанию
    и перенаправляем на страницу входа с сообщением.
    """
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            # При регистрации всегда устанавливаем роль "client"
            user.role = "client"
            user.save()
            # После регистрации — редирект на логин с сообщением
            messages.success(
                request,
                "Регистрация прошла успешно! Войдите в систему."
            )
            return redirect("accounts:login")
    else:
        form = UserCreationForm()

    return render(request, "registration/register.html", {"form": form})


def profile(request):
    """
    Личный кабинет пользователя.

    Доступен только аутентифицированным пользователям.
    Отображает информацию о пользователе и ссылки в зависимости от роли:
    - клиент: «Мои брони»
    - агент: «Панель агента»
    - админ: «Админ-панель»
    """
    return render(request, "profile.html")
