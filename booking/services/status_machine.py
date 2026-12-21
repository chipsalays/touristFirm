"""Сервисный слой для управления статусами бронирований."""

import logging

from django.core.exceptions import ValidationError

logger = logging.getLogger(__name__)

# Разрешённые переходы: ключ = текущий статус, значение = список допустимых следующих
ALLOWED_TRANSITIONS = {
    "created": ["pending", "cancelled"],
    "pending": ["confirmed", "cancelled"],
    "confirmed": ["paid", "cancelled"],
    "paid": [],
    "cancelled": [],
}


class StatusMachine:
    """
    Машина состояний для бронирований.

    Проверяет разрешённые переходы и права пользователя на действие.
    """

    @staticmethod
    def can_transition(from_status, to_status):
        """Проверяет, разрешён ли переход из from_status в to_status."""
        allowed = ALLOWED_TRANSITIONS.get(from_status, [])
        return to_status in allowed

    @staticmethod
    def transition(booking, to_status, user):
        from_status = booking.status

        if not StatusMachine.can_transition(from_status, to_status):
            raise ValidationError(
                "Нельзя перевести бронь из '%s' в '%s'" % (from_status, to_status)
            )

        StatusMachine._check_permissions(booking, to_status, user)

        booking.status = to_status
        booking.save()

        # Отправляем письмо после сохранения (не внутри транзакции)
        try:
            from booking.services.notifications import send_status_email
            send_status_email(booking)
        except Exception:
            logger.exception("Ошибка отправки письма для брони #%d", booking.pk)

        return booking

    @staticmethod
    def _check_permissions(booking, to_status, user):
        if user.role in ("agent", "admin"):
            return

        if to_status == "cancelled" and booking.user == user:
            return

        if to_status == "pending" and booking.user == user:
            return

        if to_status == "paid" and booking.user == user:
            return

        raise ValidationError("У вас нет прав для этого действия")
