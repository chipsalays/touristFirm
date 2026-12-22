"""URL-конфигурация проекта TurFirm.

Подключает админ-панель Django, маршруты core (главная),
accounts (аутентификация), catalog (каталог туров) и booking (бронирования).
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("core.urls")),
    path("accounts/", include("accounts.urls")),
    path("catalog/", include("catalog.urls")),
    path("booking/", include("booking.urls")),
    path("adminpanel/", include("adminpanel.urls")),
    path("blog/", include("blog.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
else:
    # Production — WhiteNoise не раздаёт media, нужен отдельный view
    from django.views.static import serve
    urlpatterns += path("media/<path:path>", serve, {"document_root": str(settings.MEDIA_ROOT)})
