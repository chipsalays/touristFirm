from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """
    Кастомная модель пользователя.

    Наследуется от AbstractUser, чтобы сохранить стандартные поля Django
    (username, email, password, is_active, is_staff, is_superuser и др.)
    и добавить своё поле role для разграничения ролей.
    """

    # Выбор роли пользователя
    # client — обычный клиент туристической фирмы
    # agent — агент (сотрудник фирмы)
    # admin — администратор системы
    ROLE_CHOICES = (
        ("client", "Клиент"),
        ("agent", "Агент"),
        ("admin", "Администратор"),
    )

    # Поле role: не обязательно, по умолчанию — "client"
    # blank=True разрешает пустое значение в формах,
    # но в нашем случае default гарантирует значение всегда.
    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default="client",
    )

    class Meta:
        # Русские названия для админ-панели и ORM
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        # Возвращаем username в формате: "username (роль)"
        # Например: "ivanov (Клиент)"
        return f"{self.username} ({self.get_role_display()})"
