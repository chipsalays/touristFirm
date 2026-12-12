from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    ROLE_CHOICES = (
        ("client", "Клиент"),
        ("agent", "Агент"),
        ("admin", "Администратор"),
    )

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default="client",
    )

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
