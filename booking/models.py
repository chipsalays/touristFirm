from django.db import models
from django.conf import settings

from accounts.models import User


class Booking(models.Model):
    STATUS_CHOICES = (
        ("created", "Создана"),
        ("pending", "На рассмотрении"),
        ("confirmed", "Подтверждена"),
        ("paid", "Оплачена"),
        ("cancelled", "Отменена"),
    )

    user = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        verbose_name="Клиент",
        related_name="bookings",
    )
    tour = models.ForeignKey(
        "catalog.Tour",
        on_delete=models.PROTECT,
        verbose_name="Тур",
        related_name="bookings",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="created",
        verbose_name="Статус",
    )
    total_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Итоговая цена",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Дата обновления",
    )

    class Meta:
        verbose_name = "Бронирование"
        verbose_name_plural = "Бронирования"
        ordering = ["-created_at"]

    def __str__(self):
        return "Booking #%d - %s (%s)" % (self.pk, self.user.username, self.get_status_display())


class Payment(models.Model):
    PAYMENT_STATUS_CHOICES = (
        ("pending", "Ожидает"),
        ("success", "Успешен"),
        ("failed", "Ошибка"),
    )

    booking = models.OneToOneField(
        Booking,
        on_delete=models.PROTECT,
        verbose_name="Бронирование",
        related_name="payment",
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Сумма",
    )
    status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default="pending",
        verbose_name="Статус платежа",
    )
    transaction_id = models.CharField(
        max_length=100,
        blank=True,
        default="",
        verbose_name="ID транзакции",
    )
    paid_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Дата оплаты",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания",
    )

    class Meta:
        verbose_name = "Платёж"
        verbose_name_plural = "Платежи"
        ordering = ["-created_at"]

    def __str__(self):
        return "Payment #%d - %s" % (self.pk, self.get_status_display())
