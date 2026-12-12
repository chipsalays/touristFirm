from django.urls import path

from . import views

app_name = "booking"

urlpatterns = [
    # Клиент
    path("create/<int:tour_id>/", views.booking_create, name="booking_create"),
    path("my/", views.my_bookings, name="my_bookings"),
    path("<int:pk>/", views.booking_detail, name="booking_detail"),
    path("<int:pk>/cancel/", views.booking_cancel, name="booking_cancel"),
    # Агент
    path("agent/bookings/", views.agent_bookings, name="agent_bookings"),
    path("agent/bookings/<int:pk>/change-status/", views.agent_change_status, name="agent_change_status"),
    path("agent/bookings/<int:pk>/pay/", views.agent_pay, name="agent_pay"),
]
