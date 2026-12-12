from datetime import date

from django.test import TestCase, Client, RequestFactory
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model
from django.urls import reverse

from accounts.models import User
from catalog.models import Country, Hotel, MealType, Tour
from booking.models import Booking, Payment
from booking.services.status_machine import StatusMachine, ALLOWED_TRANSITIONS

User = get_user_model()


class StatusMachineCanTransitionTest(TestCase):
    """Тесты метода can_transition."""

    def test_created_to_pending(self):
        self.assertTrue(StatusMachine.can_transition("created", "pending"))

    def test_created_to_cancelled(self):
        self.assertTrue(StatusMachine.can_transition("created", "cancelled"))

    def test_pending_to_confirmed(self):
        self.assertTrue(StatusMachine.can_transition("pending", "confirmed"))

    def test_pending_to_cancelled(self):
        self.assertTrue(StatusMachine.can_transition("pending", "cancelled"))

    def test_confirmed_to_paid(self):
        self.assertTrue(StatusMachine.can_transition("confirmed", "paid"))

    def test_confirmed_to_cancelled(self):
        self.assertTrue(StatusMachine.can_transition("confirmed", "cancelled"))

    def test_paid_is_final(self):
        self.assertFalse(StatusMachine.can_transition("paid", "created"))
        self.assertFalse(StatusMachine.can_transition("paid", "confirmed"))

    def test_cancelled_is_final(self):
        self.assertFalse(StatusMachine.can_transition("cancelled", "pending"))
        self.assertFalse(StatusMachine.can_transition("cancelled", "created"))

    def test_created_to_paid_forbidden(self):
        self.assertFalse(StatusMachine.can_transition("created", "paid"))

    def test_pending_to_paid_forbidden(self):
        self.assertFalse(StatusMachine.can_transition("pending", "paid"))


class StatusMachineTransitionTest(TestCase):
    """Тесты метода transition."""

    def setUp(self):
        self.client_user = User.objects.create_user(username="client1", password="test123", role="client")
        self.agent_user = User.objects.create_user(username="agent1", password="test123", role="agent")
        self.country = Country.objects.create(name="Турция")
        self.hotel = Hotel.objects.create(name="Rixos Premium 5", stars=5, country=self.country)
        self.meal = MealType.objects.create(name="Всё включено")
        self.tour = Tour.objects.create(
            title="Отдых в Анталии",
            country=self.country, hotel=self.hotel, meal_type=self.meal,
            price=50000.00,
            available_from=date(2026, 6, 1), available_to=date(2026, 6, 14),
            created_by=self.agent_user,
        )

    def test_client_cannot_confirm_booking(self):
        """Клиент не может подтвердить бронь (только агент)."""
        booking = Booking.objects.create(user=self.client_user, tour=self.tour, total_price=50000.00, status="pending")
        with self.assertRaises(ValidationError):
            StatusMachine.transition(booking, "confirmed", self.client_user)

    def test_client_cannot_pay_booking(self):
        """Клиент не может оплатить бронь (только агент)."""
        booking = Booking.objects.create(user=self.client_user, tour=self.tour, total_price=50000.00, status="confirmed")
        with self.assertRaises(ValidationError):
            StatusMachine.transition(booking, "paid", self.client_user)

    def test_client_can_cancel_own_booking_in_created(self):
        """Клиент может отменить свою бронь в created."""
        booking = Booking.objects.create(user=self.client_user, tour=self.tour, total_price=50000.00, status="created")
        StatusMachine.transition(booking, "cancelled", self.client_user)
        self.assertEqual(booking.status, "cancelled")

    def test_client_can_cancel_own_booking_in_pending(self):
        """Клиент может отменить свою бронь в pending."""
        booking = Booking.objects.create(user=self.client_user, tour=self.tour, total_price=50000.00, status="pending")
        StatusMachine.transition(booking, "cancelled", self.client_user)
        self.assertEqual(booking.status, "cancelled")

    def test_client_cannot_cancel_paid_booking(self):
        """Клиент не может отменить оплаченную бронь."""
        booking = Booking.objects.create(user=self.client_user, tour=self.tour, total_price=50000.00, status="paid")
        with self.assertRaises(ValidationError):
            StatusMachine.transition(booking, "cancelled", self.client_user)

    def test_agent_can_confirm_booking(self):
        """Агент может подтвердить бронь."""
        booking = Booking.objects.create(user=self.client_user, tour=self.tour, total_price=50000.00, status="pending")
        StatusMachine.transition(booking, "confirmed", self.agent_user)
        self.assertEqual(booking.status, "confirmed")

    def test_agent_can_pay_booking(self):
        """Агент может отметить оплату."""
        booking = Booking.objects.create(user=self.client_user, tour=self.tour, total_price=50000.00, status="confirmed")
        StatusMachine.transition(booking, "paid", self.agent_user)
        self.assertEqual(booking.status, "paid")

    def test_agent_cannot_confirm_cancelled_booking(self):
        """Нельзя подтвердить отменённую бронь."""
        booking = Booking.objects.create(user=self.client_user, tour=self.tour, total_price=50000.00, status="cancelled")
        with self.assertRaises(ValidationError):
            StatusMachine.transition(booking, "confirmed", self.agent_user)
