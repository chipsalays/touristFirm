from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    # Главная страница
    path("", views.home, name="home"),
]
