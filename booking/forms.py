from django import forms
from django.core.validators import MinValueValidator, RegexValidator


class BookingForm(forms.Form):
    """Форма бронирования тура."""
    
    full_name = forms.CharField(
        max_length=200,
        label="ФИО",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Иванов Иван Иванович",
        }),
    )
    phone = forms.CharField(
        max_length=20,
        label="Телефон",
        validators=[
            RegexValidator(
                regex=r"^[\+]?[0-9\s\-\(\)]{7,20}$",
                message="Введите корректный номер телефона",
            ),
        ],
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "+7 (999) 123-45-67",
        }),
    )
    email = forms.EmailField(
        max_length=254,
        label="Email",
        widget=forms.EmailInput(attrs={
            "class": "form-control",
            "placeholder": "example@mail.ru",
        }),
    )
    guests = forms.IntegerField(
        min_value=1,
        max_value=20,
        label="Количество человек",
        initial=1,
        validators=[MinValueValidator(1)],
        widget=forms.NumberInput(attrs={
            "class": "form-control",
            "min": "1",
            "max": "20",
        }),
    )
    comments = forms.CharField(
        label="Комментарии",
        required=False,
        widget=forms.Textarea(attrs={
            "class": "form-control",
            "rows": 3,
            "placeholder": "Пожелания по бронированию...",
        }),
    )


class PaymentForm(forms.Form):
    """Форма фейковой оплаты."""
    
    PAYMENT_METHODS = (
        ("card", "Банковская карта"),
        ("sbp", "СБП (Система быстрых платежей)"),
        ("cash", "Наличными в офисе"),
    )
    
    payment_method = forms.ChoiceField(
        choices=PAYMENT_METHODS,
        label="Способ оплаты",
        widget=forms.Select(attrs={
            "class": "form-select",
        }),
    )
    card_number = forms.CharField(
        max_length=19,
        label="Номер карты",
        required=False,
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "0000 0000 0000 0000",
        }),
    )
