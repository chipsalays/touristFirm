from django import forms
from django.contrib.auth.forms import UserCreationForm

from accounts.models import User


class CustomUserCreationForm(UserCreationForm):
    """
    Расширенная форма регистрации с полем email.

    Наследуется от стандартной UserCreationForm Django
    и добавляет обязательное поле email.
    """

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")
        # Поля для отображения в шаблоне
        field_classes = {
            "email": forms.EmailField,
        }
