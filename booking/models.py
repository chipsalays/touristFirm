from django.db import models
from django.conf import settings

from accounts.models import User


# =============================================================================
# Бронирования
# =============================================================================


class Booking(models.Model):
    """
    Бронирование тура клиентом.
    Связывает пользователя с конкретным туром и хранит статус бронирования.
    """

    # Возможные статусы бронирования
    # created — бронь создана, но не подтверждена
    # pending — на рассмотрении у менеджера
    # confirmed — подтверждена менеджером
    # paid — оплачена клиентом
    # cancelled — отменена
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


# =============================================================================
# Платежи
# =============================================================================


class Payment(models.Model):
    """
    Платёж за бронирование.
    Связь OneToOne: одно бронирование — один платёж.
    transaction_id — имитация идентификатора транзакции платёжной системы.
    """

    # Возможные статусы платежа
    # pending — платёж ожидает обработки
    # success — успешно обработан
    # failed — ошибка обработки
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
