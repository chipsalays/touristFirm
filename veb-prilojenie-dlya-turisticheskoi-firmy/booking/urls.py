from django.urls import path

from . import views

app_name = "booking"

urlpatterns = [
    path("create/<int:tour_id>/", views.booking_create, name="booking_create"),
    path("<int:pk>/payment/", views.payment, name="payment"),
    path("my/", views.my_bookings, name="my_bookings"),
    path("<int:pk>/", views.booking_detail, name="booking_detail"),
    path("<int:pk>/cancel/", views.booking_cancel, name="booking_cancel"),
    path("<int:pk>/download-voucher/", views.download_voucher, name="download_voucher"),
    path("<int:pk>/upload-voucher/", views.upload_voucher, name="upload_voucher"),
    path("agent/bookings/", views.agent_bookings, name="agent_bookings"),
    path("agent/bookings/<int:pk>/change-status/", views.agent_change_status, name="agent_change_status"),
    path("agent/bookings/<int:pk>/pay/", views.agent_pay, name="agent_pay"),
]
