from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone

from .models import Tour


class TourForm(forms.ModelForm):
    """Форма для создания и редактирования тура."""

    class Meta:
        model = Tour
        fields = ["title", "country", "hotel", "meal_type", "price", "available_from", "available_to", "image"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "country": forms.Select(attrs={"class": "form-select"}),
            "hotel": forms.Select(attrs={"class": "form-select"}),
            "meal_type": forms.Select(attrs={"class": "form-select"}),
            "price": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "available_from": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "available_to": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "image": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }

    def clean(self):
        cleaned_data = super().clean()
        available_from = cleaned_data.get("available_from")
        available_to = cleaned_data.get("available_to")
        price = cleaned_data.get("price")

        if available_from and available_to and available_to < available_from:
            raise ValidationError("Дата окончания не может быть раньше даты начала")

        if price and price <= 0:
            raise ValidationError("Цена должна быть больше нуля")

        return cleaned_data
