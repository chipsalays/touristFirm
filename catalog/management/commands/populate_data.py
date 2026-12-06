from datetime import date

from django.core.management.base import BaseCommand

from accounts.models import User
from catalog.models import Country, Hotel, MealType, Tour
from booking.models import Booking, Payment


class Command(BaseCommand):
    help = "Создаёт тестовые данные для проверки админки"

    def handle(self, *args, **options):
        self.stdout.write("Создание тестовых данных...")

        # 1. Суперпользователь (если нет)
        admin, _ = User.objects.get_or_create(
            username="admin",
            defaults={"is_superuser": True, "is_staff": True, "role": "admin"},
        )

        # 2. Агент (создатель туров)
        agent, _ = User.objects.get_or_create(
            username="agent1",
            defaults={"role": "agent"},
        )

        # 3. Клиент
        client, _ = User.objects.get_or_create(
            username="client1",
            defaults={"role": "client"},
        )

        # 4. Страна
        country, _ = Country.objects.get_or_create(
            name="Турция",
        )

        # 5. Отель
        hotel, _ = Hotel.objects.get_or_create(
            name="Rixos Premium 5",
            defaults={"stars": 5, "country": country},
        )

        # 6. Тип питания
        meal, _ = MealType.objects.get_or_create(
            name="Всё включено",
        )

        # 7. Тур
        tour, _ = Tour.objects.get_or_create(
            title="Отдых в Анталии — Rixos Premium",
            defaults={
                "country": country,
                "hotel": hotel,
                "meal_type": meal,
                "price": 89990.00,
                "available_from": date(2026, 6, 1),
                "available_to": date(2026, 9, 30),
                "is_active": True,
                "created_by": agent,
            },
        )

        # 8. Бронирование
        booking, _ = Booking.objects.get_or_create(
            user=client,
            tour=tour,
            defaults={
                "status": "confirmed",
                "total_price": 89990.00,
            },
        )

        # 9. Платёж
        payment, _ = Payment.objects.get_or_create(
            booking=booking,
            defaults={
                "amount": 89990.00,
                "status": "success",
                "transaction_id": "TXN-2026-001",
            },
        )

        self.stdout.write(self.style.SUCCESS(
            "Test data created successfully!"
        ))
        self.stdout.write("  Country: %s" % country)
        self.stdout.write("  Hotel: %s" % hotel)
        self.stdout.write("  Meal: %s" % meal)
        self.stdout.write("  Tour: %s" % tour)
        self.stdout.write("  Booking: %s - %s" % (
            booking, booking.get_status_display()))
        self.stdout.write("  Payment: %s - %s" % (
            payment, payment.get_status_display()))
