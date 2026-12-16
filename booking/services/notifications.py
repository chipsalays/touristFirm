import logging
from django.conf import settings
from django.core.mail import send_mail

logger = logging.getLogger(__name__)


def send_status_email(booking):
    """
    Отправляет письмо клиенту при смене статуса брони.
    Вызывается после сохранения брони, чтобы письмо не откатилось при ошибке транзакции.
    """
    status_names = dict(booking.STATUS_CHOICES)
    subject = "Статус вашей брони #%d изменён на %s" % (
        booking.pk,
        status_names.get(booking.status, booking.status),
    )
    message = (
        "Здравствуйте, %s!\n\n"
        "Статус вашей брони №%d изменён на: %s\n"
        "Тур: %s\n"
        "Сумма: %s ₽\n\n"
        "Подробнее: http://127.0.0.1:8000/booking/%d/\n\n"
        "С уважением, TurFirm"
        % (
            booking.user.username,
            booking.pk,
            status_names.get(booking.status, booking.status),
            booking.tour.title,
            booking.total_price,
            booking.pk,
        )
    )

    email_host = getattr(settings, "EMAIL_HOST", None)
    if not email_host:
        logger.info("SMTP не настроен — письмо сохранено в лог: %s", subject)
        return

    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[booking.user.email],
            fail_silently=False,
        )
        logger.info("Письмо отправлено на %s", booking.user.email)
    except Exception:
        logger.exception("Ошибка отправки письма на %s", booking.user.email)
