"""URL-конфигурация проекта TurFirm.

Подключает админ-панель Django, маршруты core (главная),
accounts (аутентификация), catalog (каталог туров) и booking (бронирования).
"""

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("core.urls")),
    path("accounts/", include("accounts.urls")),
    path("catalog/", include("catalog.urls")),
    path("booking/", include("booking.urls")),
    path("adminpanel/", include("adminpanel.urls")),
    path("blog/", include("blog.urls")),
]
