from django import forms
from django.core.mail import send_mail
from django.conf import settings
from django.core.exceptions import ValidationError


class FeedbackForm(forms.Form):
    name = forms.CharField(
        label="Ваше имя",
        max_length=100,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Иван Иванов"}),
    )
    email = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(attrs={"class": "form-control", "placeholder": "ivan@example.com"}),
    )
    message = forms.CharField(
        label="Сообщение",
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 5, "placeholder": "Ваше сообщение..."}),
    )

    def clean_name(self):
        name = self.cleaned_data.get("name")
        if not name.strip():
            raise ValidationError("Имя не может быть пустым")
        special_chars = "!@#$%^&*()+=[]{};':\"\\|<>/?`~"
        for char in special_chars:
            if char in name:
                raise ValidationError("Имя не должно содержать специальных символов")
        return name.strip()

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if not email:
            raise ValidationError("Email обязателен")
        return email.strip()

    def clean_message(self):
        message = self.cleaned_data.get("message")
        if not message.strip():
            raise ValidationError("Сообщение не может быть пустым")
        if len(message.strip()) < 10:
            raise ValidationError("Сообщение должно быть не менее 10 символов")
        return message.strip()


def send_feedback(data):
    subject = "Обратная связь с сайта TurFirm"
    message = (
        "От: %s <%s>\n\n"
        "%s"
        % (data["name"], data["email"], data["message"])
    )
    email_host = getattr(settings, "EMAIL_HOST", None)
    if not email_host:
        import logging
        logger = logging.getLogger(__name__)
        logger.info("SMTP не настроен — сообщение сохранено в лог: %s", data["message"])
        return
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.EMAIL_HOST_USER or "admin@tourfirm.local"],
            fail_silently=False,
        )
    except Exception:
        import logging
        logger = logging.getLogger(__name__)
        logger.exception("Ошибка отправки сообщения обратной связи")
