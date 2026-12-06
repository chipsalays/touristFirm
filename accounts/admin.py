from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """
    Админ-регистрация кастомной модели User.

    Наследуется от BaseUserAdmin (стандартный админ Django для AbstractUser),
    чтобы сохранить все стандартные настройки (поля, фильтры, поиск).
    Добавляем поле role в list_display, чтобы роль была видна в таблице.
    """

    # Отображаемые столбцы в списке пользователей
    list_display = ("username", "email", "role", "is_staff")

    # Фильтры в боковой панели
    list_filter = ("role", "is_staff", "is_active")

    # Поиск по username и email
    search_fields = ("username", "email")
