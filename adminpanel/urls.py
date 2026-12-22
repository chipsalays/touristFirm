from django.urls import path

from . import views

app_name = "adminpanel"

urlpatterns = [
    path("users/", views.user_list, name="user_list"),
    path("users/<int:pk>/change-role/", views.change_role, name="change_role"),
    path("users/<int:pk>/toggle-active/", views.toggle_active, name="toggle_active"),
]
