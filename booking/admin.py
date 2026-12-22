from django.contrib import admin

from .models import Booking, Payment


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    """Админка для управления бронированиями."""

    list_display = (
        "id",
        "user",
        "tour",
        "status",
        "total_price",
        "created_at",
    )
    list_filter = ("status",)
    search_fields = ("user__username", "tour__title")
    readonly_fields = ("created_at", "updated_at")


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    """Админка для управления платежами."""

    list_display = (
        "id",
        "booking",
        "amount",
        "status",
        "transaction_id",
        "paid_at",
        "created_at",
    )
    list_filter = ("status",)
    search_fields = ("transaction_id", "booking__user__username")
    readonly_fields = ("created_at",)
