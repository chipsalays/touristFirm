from django.shortcuts import render


def home(request):
    """
    Главная страница приложения.
    Отображает приветствие и краткое описание функционала.
    """
    return render(request, "home.html")
