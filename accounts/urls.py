from django.urls import path
from django.contrib.auth import views as auth_views

from . import views

app_name = "accounts"

urlpatterns = [
    # Регистрация нового пользователя
    path("register/", views.register, name="register"),
    # Вход — явный view с отладкой
    path("login/", views.login_view, name="login"),
    # Выход — стандартный LogoutView Django
    path(
        "logout/",
        auth_views.LogoutView.as_view(),
        name="logout",
    ),
    # Личный кабинет
    path("profile/", views.profile, name="profile"),
]
