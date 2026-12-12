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
        """
        Выполняет переход бронирования в новый статус.

        Аргументы:
            booking — объект Booking.
            to_status — целевой статус (строка).
            user — пользователь, выполняющий действие.

        Возвращает:
            Booking — обновлённый объект.

        Raises:
            ValidationError — если переход запрещён или у пользователя нет прав.
        """
        from_status = booking.status

        # Проверяем, что переход вообще разрешён
        if not StatusMachine.can_transition(from_status, to_status):
            raise ValidationError(
                f"Нельзя перевести бронь из '{from_status}' в '{to_status}'"
            )

        # Проверяем права пользователя
        StatusMachine._check_permissions(booking, to_status, user)

        # Выполняем переход
        booking.status = to_status
        booking.save()

        # Логируем действие
        logger.info(
            "Бронь #%d: %s (%s) изменил статус с '%s' на '%s'",
            booking.pk,
            user.username,
            user.role,
            from_status,
            to_status,
        )

        return booking

    @staticmethod
    def _check_permissions(booking, to_status, user):
        """Проверяет, имеет ли пользователь право на действие."""
        # Агент и админ могут делать всё
        if user.role in ("agent", "admin"):
            return

        # Клиент может только отменить свою бронь или отправить на рассмотрение
        if to_status == "cancelled" and booking.user == user:
            return

        # Клиент может отправить бронь в pending (запрос на подтверждение)
        if to_status == "pending" and booking.user == user:
            return

        # Остальные действия — только для агента/админа
        raise ValidationError("У вас нет прав для этого действия")
