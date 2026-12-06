from django.contrib import admin

from .models import Country, Hotel, MealType, Tour


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    """Админка для справочника стран."""

    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Hotel)
class HotelAdmin(admin.ModelAdmin):
    """Админка для справочника отелей."""

    list_display = ("name", "stars", "country")
    list_filter = ("country", "stars")
    search_fields = ("name",)


@admin.register(MealType)
class MealTypeAdmin(admin.ModelAdmin):
    """Админка для справочника типов питания."""

    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Tour)
class TourAdmin(admin.ModelAdmin):
    """Админка для управления турами."""

    list_display = (
        "title",
        "country",
        "hotel",
        "price",
        "is_active",
        "created_by",
        "created_at",
    )
    list_filter = ("is_active", "country", "hotel", "meal_type")
    search_fields = ("title",)
    # Поля, доступные для редактирования в форме
    list_editable = ("is_active",)
    # Поля для отображения в режиме детального просмотра
    fields = (
        "title",
        "country",
        "hotel",
        "meal_type",
        "price",
        "available_from",
        "available_to",
        "is_active",
        "created_by",
        "created_at",
    )
    # created_at — только для чтения
    readonly_fields = ("created_at",)
