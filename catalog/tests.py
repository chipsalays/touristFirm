from datetime import date

from django.core.exceptions import ValidationError
from django.test import TestCase

from accounts.models import User
from catalog.models import Country, Hotel, MealType, Tour


class CountryModelTest(TestCase):
    """Тесты для модели Country."""

    def test_create_country(self):
        """Создание страны с корректными данными."""
        country = Country.objects.create(name="Турция")
        self.assertEqual(country.name, "Турция")
        self.assertEqual(str(country), "Турция")


class HotelModelTest(TestCase):
    """Тесты для модели Hotel."""

    def setUp(self):
        """Создаём страну для тестов."""
        self.country = Country.objects.create(name="Турция")

    def test_create_hotel(self):
        """Создание отеля с корректными данными."""
        hotel = Hotel.objects.create(
            name="Rixos Premium 5",
            stars=5,
            country=self.country,
        )
        self.assertEqual(hotel.name, "Rixos Premium 5")
        self.assertEqual(hotel.stars, 5)
        self.assertEqual(str(hotel), "Rixos Premium 5 (5)")

    def test_hotel_stars_validation(self):
        """Валидация звёзд: значение должно быть от 1 до 5."""
        # Минимальное значение — должно пройти
        hotel_min = Hotel.objects.create(
            name="Hotel 1★",
            stars=1,
            country=self.country,
        )
        self.assertEqual(hotel_min.stars, 1)

        # Максимальное значение — должно пройти
        hotel_max = Hotel.objects.create(
            name="Hotel 5★",
            stars=5,
            country=self.country,
        )
        self.assertEqual(hotel_max.stars, 5)


class MealTypeModelTest(TestCase):
    """Тесты для модели MealType."""

    def test_create_meal_type(self):
        """Создание типа питания с корректными данными."""
        meal = MealType.objects.create(name="Всё включено")
        self.assertEqual(meal.name, "Всё включено")
        self.assertEqual(str(meal), "Всё включено")


class TourModelTest(TestCase):
    """Тесты для модели Tour."""

    def setUp(self):
        """Создаём связанные объекты для тестов."""
        self.user = User.objects.create_user(
            username="agent1",
            password="testpass123",
            role="agent",
        )
        self.country = Country.objects.create(name="Египет")
        self.hotel = Hotel.objects.create(
            name="Hilton Sharm Beach",
            stars=5,
            country=self.country,
        )
        self.meal = MealType.objects.create(name="Ультра всё включено")

    def test_create_tour(self):
        """Создание тура с корректными данными."""
        tour = Tour.objects.create(
            title="Отдых в Хургаде",
            country=self.country,
            hotel=self.hotel,
            meal_type=self.meal,
            price=45000.00,
            available_from=date(2026, 6, 1),
            available_to=date(2026, 6, 14),
            created_by=self.user,
        )
        self.assertEqual(tour.title, "Отдых в Хургаде")
        self.assertEqual(tour.price, 45000.00)
        self.assertEqual(str(tour), "Отдых в Хургаде")

    def test_tour_validation_available_to_before_available_from(self):
        """
        Ошибка валидации: available_to не может быть раньше available_from.
        """
        tour = Tour(
            title="Некорректный тур",
            country=self.country,
            hotel=self.hotel,
            meal_type=self.meal,
            price=30000.00,
            available_from=date(2026, 7, 10),
            available_to=date(2026, 7, 1),  # раньше даты начала
            created_by=self.user,
        )
        # clean() должен вызвать ValidationError
        with self.assertRaises(ValidationError):
            tour.clean()

    def test_tour_validation_price_must_be_positive(self):
        """Цена тура должна быть больше нуля."""
        tour = Tour(
            title="Бесплатный тур",
            country=self.country,
            hotel=self.hotel,
            meal_type=self.meal,
            price=-100.00,
            available_from=date(2026, 8, 1),
            available_to=date(2026, 8, 10),
            created_by=self.user,
        )
        with self.assertRaises(ValidationError):
            tour.clean()
