from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError

from accounts.models import User


# =============================================================================
# Справочники (категории)
# =============================================================================


class Country(models.Model):
    """
    Страна — справочник стран, куда отправляются туры.
    """

    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Название страны",
    )

    class Meta:
        verbose_name = "Страна"
        verbose_name_plural = "Страны"

    def __str__(self):
        return self.name


class Hotel(models.Model):
    """
    Отель — гостиница, привязанная к конкретной стране.
    Поле stars хранит рейтинг от 1 до 5 звёзд.
    """

    name = models.CharField(
        max_length=200,
        verbose_name="Название отеля",
    )
    stars = models.IntegerField(
        verbose_name="Количество звёзд",
        validators=[
            MinValueValidator(1, "Минимум 1 звезда"),
            MaxValueValidator(5, "Максимум 5 звёзд"),
        ],
    )
    country = models.ForeignKey(
        Country,
        on_delete=models.PROTECT,  # Нельзя удалить страну, если есть отели
        verbose_name="Страна",
        related_name="hotels",
    )

    class Meta:
        verbose_name = "Отель"
        verbose_name_plural = "Отели"

    def __str__(self):
        return "%s (%d)" % (self.name, self.stars)


class MealType(models.Model):
    """
    Тип питания — справочник вариантов питания в отеле.
    """

    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Название типа питания",
    )

    class Meta:
        verbose_name = "Тип питания"
        verbose_name_plural = "Типы питания"

    def __str__(self):
        return self.name


# =============================================================================
# Туры
# =============================================================================


class Tour(models.Model):
    """
    Тур — основное предложение туристической фирмы.
    Содержит информацию о стране, отеле, типе питания, цене и датах.
    """

    title = models.CharField(
        max_length=255,
        verbose_name="Название тура",
    )
    country = models.ForeignKey(
        Country,
        on_delete=models.PROTECT,
        verbose_name="Страна",
        related_name="tours",
    )
    hotel = models.ForeignKey(
        Hotel,
        on_delete=models.PROTECT,
        verbose_name="Отель",
        related_name="tours",
    )
    meal_type = models.ForeignKey(
        MealType,
        on_delete=models.PROTECT,
        verbose_name="Тип питания",
        related_name="tours",
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Цена (₽)",
    )
    available_from = models.DateField(
        verbose_name="Дата начала",
    )
    available_to = models.DateField(
        verbose_name="Дата окончания",
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name="Активен",
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        verbose_name="Создатель",
        related_name="created_tours",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания",
    )

    class Meta:
        verbose_name = "Тур"
        verbose_name_plural = "Туры"
        # Сортировка по дате создания (новые первыми)
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    def clean(self):
        """
        Валидация данных перед сохранением.
        - available_to не может быть раньше available_from.
        - Цена должна быть больше нуля.
        """
        super().clean()

        if self.available_from and self.available_to:
            if self.available_to < self.available_from:
                raise ValidationError(
                    {
                        "available_to": (
                            "Дата окончания не может быть раньше даты начала"
                        )
                    }
                )

        if self.price and self.price <= 0:
            raise ValidationError(
                {"price": "Цена должна быть больше нуля"}
            )
