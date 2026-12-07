"""URL-конфигурация проекта TurFirm.

Подключает админ-панель Django, маршруты приложения core (главная)
и маршруты приложения accounts (аутентификация).
"""

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    # Админ-панель Django
    path("admin/", admin.site.urls),
    # Маршруты core (главная страница)
    path("", include("core.urls")),
    # Маршруты accounts (вход, регистрация, профиль)
    path("accounts/", include("accounts.urls")),
]
