from datetime import date
from io import BytesIO
from unittest.mock import patch, MagicMock

from django.test import TestCase, Client, override_settings
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.auth import get_user_model
from django.urls import reverse

from accounts.models import User
from catalog.models import Country, Hotel, MealType, Tour
from booking.models import Booking, Payment
from booking.services.status_machine import StatusMachine, ALLOWED_TRANSITIONS
from booking.services.notifications import send_status_email

User = get_user_model()


class StatusMachineCanTransitionTest(TestCase):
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
        booking = Booking.objects.create(user=self.client_user, tour=self.tour, total_price=50000.00, status="pending")
        with self.assertRaises(ValidationError):
            StatusMachine.transition(booking, "confirmed", self.client_user)

    def test_client_cannot_pay_booking(self):
        booking = Booking.objects.create(user=self.client_user, tour=self.tour, total_price=50000.00, status="confirmed")
        with self.assertRaises(ValidationError):
            StatusMachine.transition(booking, "paid", self.client_user)

    def test_client_can_cancel_own_booking_in_created(self):
        booking = Booking.objects.create(user=self.client_user, tour=self.tour, total_price=50000.00, status="created")
        StatusMachine.transition(booking, "cancelled", self.client_user)
        self.assertEqual(booking.status, "cancelled")

    def test_client_can_cancel_own_booking_in_pending(self):
        booking = Booking.objects.create(user=self.client_user, tour=self.tour, total_price=50000.00, status="pending")
        StatusMachine.transition(booking, "cancelled", self.client_user)
        self.assertEqual(booking.status, "cancelled")

    def test_client_cannot_cancel_paid_booking(self):
        booking = Booking.objects.create(user=self.client_user, tour=self.tour, total_price=50000.00, status="paid")
        with self.assertRaises(ValidationError):
            StatusMachine.transition(booking, "cancelled", self.client_user)

    def test_agent_can_confirm_booking(self):
        booking = Booking.objects.create(user=self.client_user, tour=self.tour, total_price=50000.00, status="pending")
        StatusMachine.transition(booking, "confirmed", self.agent_user)
        self.assertEqual(booking.status, "confirmed")

    def test_agent_can_pay_booking(self):
        booking = Booking.objects.create(user=self.client_user, tour=self.tour, total_price=50000.00, status="confirmed")
        StatusMachine.transition(booking, "paid", self.agent_user)
        self.assertEqual(booking.status, "paid")

    def test_agent_cannot_confirm_cancelled_booking(self):
        booking = Booking.objects.create(user=self.client_user, tour=self.tour, total_price=50000.00, status="cancelled")
        with self.assertRaises(ValidationError):
            StatusMachine.transition(booking, "confirmed", self.agent_user)


class VoucherModelTest(TestCase):
    def test_voucher_extension_validation(self):
        country = Country.objects.create(name="TR")
        hotel = Hotel.objects.create(name="H", stars=5, country=country)
        meal = MealType.objects.create(name="Z")
        agent = User.objects.create_user(username="a1", password="t1", role="agent")
        tour = Tour.objects.create(title="T", country=country, hotel=hotel, meal_type=meal,
                                   price=100, available_from=date(2026,1,1), available_to=date(2026,1,10),
                                   created_by=agent)
        booking = Booking(user=User.objects.create_user(username="c1", password="t1", role="client"),
                          tour=tour, total_price=100)
        booking.voucher = SimpleUploadedFile("test.exe", b"fake", content_type="application/octet-stream")
        with self.assertRaises(ValidationError):
            booking.clean()

    def test_voucher_size_validation(self):
        country = Country.objects.create(name="TR")
        hotel = Hotel.objects.create(name="H", stars=5, country=country)
        meal = MealType.objects.create(name="Z")
        agent = User.objects.create_user(username="a1", password="t1", role="agent")
        tour = Tour.objects.create(title="T", country=country, hotel=hotel, meal_type=meal,
                                   price=100, available_from=date(2026,1,1), available_to=date(2026,1,10),
                                   created_by=agent)
        booking = Booking(user=User.objects.create_user(username="c1", password="t1", role="client"),
                          tour=tour, total_price=100)
        booking.voucher = SimpleUploadedFile("big.pdf", b"x" * (6 * 1024 * 1024), content_type="application/pdf")
        with self.assertRaises(ValidationError):
            booking.clean()


class VoucherUploadViewTest(TestCase):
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
        self.booking = Booking.objects.create(user=self.client_user, tour=self.tour, total_price=50000.00)

    def test_agent_upload_voucher(self):
        self.client.login(username="agent1", password="test123")
        pdf_file = SimpleUploadedFile("voucher.pdf", b"%PDF-1.4 fake pdf content", content_type="application/pdf")
        response = self.client.post(reverse("booking:upload_voucher", args=[self.booking.pk]), {"voucher": pdf_file})
        self.assertEqual(response.status_code, 302)
        self.booking.refresh_from_db()
        self.assertTrue(self.booking.voucher)

    def test_client_cannot_upload_voucher(self):
        self.client.login(username="client1", password="test123")
        pdf_file = SimpleUploadedFile("voucher.pdf", b"%PDF-1.4 fake pdf content", content_type="application/pdf")
        response = self.client.post(reverse("booking:upload_voucher", args=[self.booking.pk]), {"voucher": pdf_file})
        self.assertEqual(response.status_code, 403)

    def test_download_own_voucher(self):
        pdf_file = SimpleUploadedFile("voucher.pdf", b"%PDF-1.4 fake pdf content", content_type="application/pdf")
        self.booking.voucher = pdf_file
        self.booking.save()
        self.client.login(username="client1", password="test123")
        response = self.client.get(reverse("booking:download_voucher", args=[self.booking.pk]))
        self.assertEqual(response.status_code, 200)

    def test_download_other_voucher(self):
        other_client = User.objects.create_user(username="client2", password="test123", role="client")
        other_booking = Booking.objects.create(user=other_client, tour=self.tour, total_price=50000.00)
        pdf_file = SimpleUploadedFile("voucher.pdf", b"%PDF-1.4 fake pdf content", content_type="application/pdf")
        other_booking.voucher = pdf_file
        other_booking.save()
        self.client.login(username="client1", password="test123")
        response = self.client.get(reverse("booking:download_voucher", args=[other_booking.pk]))
        self.assertEqual(response.status_code, 403)


class NotificationTest(TestCase):
    def setUp(self):
        self.client_user = User.objects.create_user(username="client1", password="test123", role="client", email="client@test.ru")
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
        self.booking = Booking.objects.create(user=self.client_user, tour=self.tour, total_price=50000.00, status="pending")

    @patch("booking.services.notifications.send_mail")
    @patch("booking.services.notifications.settings.EMAIL_HOST", "smtp.mailtrap.io")
    def test_send_email_on_status_change(self, mock_send_mail):
        StatusMachine.transition(self.booking, "confirmed", self.agent_user)
        mock_send_mail.assert_called_once()
        call_args = mock_send_mail.call_args
        self.assertIn(str(self.booking.pk), call_args[1]["subject"])
        self.assertIn("Подтверждена", call_args[1]["subject"])

    def test_no_smtp_does_not_crash(self):
        from django.conf import settings as conf_settings
        with patch.object(conf_settings, "EMAIL_HOST", ""):
            from booking.services.notifications import send_status_email
            send_status_email(self.booking)

    @patch("booking.services.notifications.send_mail")
    @patch("booking.services.notifications.settings.EMAIL_HOST", "smtp.mailtrap.io")
    def test_email_contains_booking_info(self, mock_send_mail):
        StatusMachine.transition(self.booking, "confirmed", self.agent_user)
        mock_send_mail.assert_called_once()
        call_args = mock_send_mail.call_args
        self.assertIn(str(self.booking.pk), call_args[1]["message"])
        self.assertIn("Подтверждена", call_args[1]["message"])
