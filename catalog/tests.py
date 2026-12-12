from datetime import date

from django.test import TestCase, Client
from django.urls import reverse

from accounts.models import User
from catalog.models import Country, Hotel, MealType, Tour


class TourListViewTest(TestCase):
    """Тесты для страницы каталога туров."""

    def setUp(self):
        self.client = Client()
        self.country = Country.objects.create(name="Турция")
        self.hotel = Hotel.objects.create(name="Rixos Premium 5", stars=5, country=self.country)
        self.meal = MealType.objects.create(name="Всё включено")
        self.user = User.objects.create_user(username="agent1", password="test123", role="agent")
        self.tour = Tour.objects.create(
            title="Отдых в Анталии",
            country=self.country,
            hotel=self.hotel,
            meal_type=self.meal,
            price=50000.00,
            available_from=date(2026, 6, 1),
            available_to=date(2026, 6, 14),
            created_by=self.user,
            is_active=True,
        )

    def test_filter_by_country(self):
        """Фильтр по стране возвращает только туры этой страны."""
        egypt = Country.objects.create(name="Египет")
        Tour.objects.create(
            title="Хургада",
            country=egypt,
            hotel=self.hotel,
            meal_type=self.meal,
            price=40000.00,
            available_from=date(2026, 7, 1),
            available_to=date(2026, 7, 10),
            created_by=self.user,
        )
        response = self.client.get(reverse("catalog:tour_list"), {"country": self.country.pk})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["page_obj"]), 1)
        self.assertEqual(response.context["page_obj"][0].title, "Отдых в Анталии")

    def test_filter_by_price_range(self):
        """Фильтр по цене от/до работает."""
        response = self.client.get(reverse("catalog:tour_list"), {"price_from": 45000, "price_to": 55000})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["page_obj"]), 1)

    def test_search_by_title(self):
        """Поиск по названию (частичное совпадение)."""
        response = self.client.get(reverse("catalog:tour_list"), {"search": "Анта"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["page_obj"]), 1)

    def test_combined_filters(self):
        """Комбинация фильтров (страна + цена)."""
        response = self.client.get(reverse("catalog:tour_list"), {
            "country": self.country.pk,
            "price_from": 40000,
            "price_to": 60000,
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["page_obj"]), 1)

    def test_inactive_tours_not_shown(self):
        """Неактивные туры не показываются в списке клиенту."""
        self.tour.is_active = False
        self.tour.save()
        response = self.client.get(reverse("catalog:tour_list"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["page_obj"]), 0)


class TourDetailViewTest(TestCase):
    """Тесты для карточки тура."""

    def setUp(self):
        self.country = Country.objects.create(name="Турция")
        self.hotel = Hotel.objects.create(name="Rixos Premium 5", stars=5, country=self.country)
        self.meal = MealType.objects.create(name="Всё включено")
        self.user = User.objects.create_user(username="agent1", password="test123", role="agent")
        self.tour = Tour.objects.create(
            title="Отдых в Анталии",
            country=self.country,
            hotel=self.hotel,
            meal_type=self.meal,
            price=50000.00,
            available_from=date(2026, 6, 1),
            available_to=date(2026, 6, 14),
            created_by=self.user,
            is_active=True,
        )

    def test_active_tour_visible(self):
        """Активный тур виден всем."""
        response = self.client.get(reverse("catalog:tour_detail", args=[self.tour.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Отдых в Анталии")

    def test_inactive_tour_404_for_anonymous(self):
        """Неактивный тур возвращает 404 для анонимного пользователя."""
        self.tour.is_active = False
        self.tour.save()
        response = self.client.get(reverse("catalog:tour_detail", args=[self.tour.pk]))
        self.assertEqual(response.status_code, 404)


class TourCreateViewTest(TestCase):
    """Тесты для создания тура."""

    def setUp(self):
        self.country = Country.objects.create(name="Турция")
        self.hotel = Hotel.objects.create(name="Rixos Premium 5", stars=5, country=self.country)
        self.meal = MealType.objects.create(name="Всё включено")
        self.agent = User.objects.create_user(username="agent1", password="test123", role="agent")
        self.client_user = User.objects.create_user(username="client1", password="test123", role="client")

    def test_client_cannot_create_tour_403(self):
        """Клиент не может зайти на /catalog/create/ (403)."""
        self.client.login(username="client1", password="test123")
        response = self.client.get(reverse("catalog:tour_create"))
        self.assertEqual(response.status_code, 403)

    def test_agent_can_create_tour(self):
        """Агент может создать тур."""
        self.client.login(username="agent1", password="test123")
        response = self.client.post(reverse("catalog:tour_create"), {
            "title": "Новый тур",
            "country": self.country.pk,
            "hotel": self.hotel.pk,
            "meal_type": self.meal.pk,
            "price": 45000.00,
            "available_from": "2026-08-01",
            "available_to": "2026-08-10",
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Tour.objects.filter(title="Новый тур").exists())


class TourEditViewTest(TestCase):
    """Тесты для редактирования тура."""

    def setUp(self):
        self.country = Country.objects.create(name="Турция")
        self.hotel = Hotel.objects.create(name="Rixos Premium 5", stars=5, country=self.country)
        self.meal = MealType.objects.create(name="Всё включено")
        self.agent = User.objects.create_user(username="agent1", password="test123", role="agent")
        self.tour = Tour.objects.create(
            title="Старый тур",
            country=self.country,
            hotel=self.hotel,
            meal_type=self.meal,
            price=50000.00,
            available_from=date(2026, 6, 1),
            available_to=date(2026, 6, 14),
            created_by=self.agent,
        )

    def test_agent_can_edit_tour(self):
        """Агент может редактировать тур."""
        self.client.login(username="agent1", password="test123")
        response = self.client.post(reverse("catalog:tour_edit", args=[self.tour.pk]), {
            "title": "Обновлённый тур",
            "country": self.country.pk,
            "hotel": self.hotel.pk,
            "meal_type": self.meal.pk,
            "price": 60000.00,
            "available_from": "2026-07-01",
            "available_to": "2026-07-14",
        })
        self.assertEqual(response.status_code, 302)
        self.tour.refresh_from_db()
        self.assertEqual(self.tour.title, "Обновлённый тур")


class TourToggleViewTest(TestCase):
    """Тесты для переключения is_active."""

    def setUp(self):
        self.country = Country.objects.create(name="Турция")
        self.hotel = Hotel.objects.create(name="Rixos Premium 5", stars=5, country=self.country)
        self.meal = MealType.objects.create(name="Всё включено")
        self.agent = User.objects.create_user(username="agent1", password="test123", role="agent")
        self.tour = Tour.objects.create(
            title="Тестовый тур",
            country=self.country,
            hotel=self.hotel,
            meal_type=self.meal,
            price=50000.00,
            available_from=date(2026, 6, 1),
            available_to=date(2026, 6, 14),
            created_by=self.agent,
            is_active=True,
        )

    def test_toggle_changes_is_active(self):
        """Toggle меняет is_active с True на False и обратно."""
        self.client.login(username="agent1", password="test123")
        response = self.client.post(reverse("catalog:tour_toggle", args=[self.tour.pk]))
        self.assertEqual(response.status_code, 302)
        self.tour.refresh_from_db()
        self.assertFalse(self.tour.is_active)

    def test_toggle_back_to_active(self):
        """Toggle возвращает тур в продажу."""
        self.tour.is_active = False
        self.tour.save()
        self.client.login(username="agent1", password="test123")
        response = self.client.post(reverse("catalog:tour_toggle", args=[self.tour.pk]))
        self.assertEqual(response.status_code, 302)
        self.tour.refresh_from_db()
        self.assertTrue(self.tour.is_active)


class TourFormValidationTest(TestCase):
    """Тесты валидации формы тура."""

    def setUp(self):
        self.country = Country.objects.create(name="Турция")
        self.hotel = Hotel.objects.create(name="Rixos Premium 5", stars=5, country=self.country)
        self.meal = MealType.objects.create(name="Всё включено")
        self.agent = User.objects.create_user(username="agent1", password="test123", role="agent")

    def test_form_rejects_invalid_dates(self):
        """Форма не принимает available_to < available_from."""
        self.client.login(username="agent1", password="test123")
        response = self.client.post(reverse("catalog:tour_create"), {
            "title": "Некорректный тур",
            "country": self.country.pk,
            "hotel": self.hotel.pk,
            "meal_type": self.meal.pk,
            "price": 50000.00,
            "available_from": "2026-08-10",
            "available_to": "2026-08-01",
        })
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)
