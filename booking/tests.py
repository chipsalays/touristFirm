from datetime import date

from django.test import TestCase
from django.conf import settings

from accounts.models import User
from catalog.models import Country, Hotel, MealType, Tour
from booking.models import Booking, Payment


class BookingModelTest(TestCase):
    """Тесты для модели Booking."""

    def setUp(self):
        """Создаём связанные объекты для тестов."""
        self.user = User.objects.create_user(
            username="client1",
            password="testpass123",
            role="client",
        )
        self.country = Country.objects.create(name="Таиланд")
        self.hotel = Hotel.objects.create(
            name="Banyan Tree Phuket",
            stars=5,
            country=self.country,
        )
        self.meal = MealType.objects.create(name="Завтрак")
        self.tour = Tour.objects.create(
            title="Путешествие в Пхукет",
            country=self.country,
            hotel=self.hotel,
            meal_type=self.meal,
            price=85000.00,
            available_from=date(2026, 9, 1),
            available_to=date(2026, 9, 15),
            created_by=self.user,
        )

    def test_create_booking_with_default_status(self):
        """
        Создание бронирования со статусом по умолчанию created.
        """
        booking = Booking.objects.create(
            user=self.user,
            tour=self.tour,
            total_price=85000.00,
        )
        self.assertEqual(booking.status, "created")
        self.assertEqual(booking.user, self.user)
        self.assertEqual(booking.tour, self.tour)
        self.assertEqual(booking.total_price, 85000.00)
        # Проверяем __str__
        self.assertIn("Booking", str(booking))
        self.assertIn("client1", str(booking))

    def test_booking_status_choices(self):
        """Проверка, что все статусы определены в choices."""
        expected_statuses = [
            "created", "pending", "confirmed", "paid", "cancelled"
        ]
        actual_statuses = [s[0] for s in Booking.STATUS_CHOICES]
        for status in expected_statuses:
            self.assertIn(status, actual_statuses)


class PaymentModelTest(TestCase):
    """Тесты для модели Payment."""

    def setUp(self):
        """Создаём связанные объекты для тестов."""
        self.user = User.objects.create_user(
            username="client2",
            password="testpass123",
            role="client",
        )
        self.country = Country.objects.create(name="ОАЭ")
        self.hotel = Hotel.objects.create(
            name="Atlantis The Palm",
            stars=5,
            country=self.country,
        )
        self.meal = MealType.objects.create(name="Полупансион")
        self.tour = Tour.objects.create(
            title="Роскошный Дубай",
            country=self.country,
            hotel=self.hotel,
            meal_type=self.meal,
            price=120000.00,
            available_from=date(2026, 10, 1),
            available_to=date(2026, 10, 10),
            created_by=self.user,
        )
        self.booking = Booking.objects.create(
            user=self.user,
            tour=self.tour,
            total_price=120000.00,
        )

    def test_payment_one_to_one_with_booking(self):
        """
        Связь Payment ↔ Booking — OneToOne.
        Создаём платёж и проверяем, что он привязан к бронированию.
        """
        payment = Payment.objects.create(
            booking=self.booking,
            amount=120000.00,
            transaction_id="TXN-2026-001",
        )
        # Проверяем связь OneToOne
        self.assertEqual(payment.booking, self.booking)
        # Обратная связь через related_name="payment"
        self.assertEqual(self.booking.payment, payment)
        self.assertEqual(payment.amount, 120000.00)
        self.assertEqual(payment.status, "pending")

    def test_payment_default_status(self):
        """Статус платежа по умолчанию — pending."""
        payment = Payment.objects.create(
            booking=self.booking,
            amount=50000.00,
        )
        self.assertEqual(payment.status, "pending")
