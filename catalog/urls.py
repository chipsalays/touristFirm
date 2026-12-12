from django.urls import path

from . import views

app_name = "catalog"

urlpatterns = [
    path("", views.tour_list, name="tour_list"),
    path("<int:pk>/", views.tour_detail, name="tour_detail"),
    path("create/", views.tour_create, name="tour_create"),
    path("<int:pk>/edit/", views.tour_edit, name="tour_edit"),
    path("<int:pk>/toggle/", views.tour_toggle, name="tour_toggle"),
    path("my-tours/", views.my_tours, name="my_tours"),
]
