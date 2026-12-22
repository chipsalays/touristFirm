from datetime import date

from django.core.management.base import BaseCommand

from accounts.models import User
from catalog.models import Country, Hotel, MealType, Tour
from booking.models import Booking, Payment


class Command(BaseCommand):
    help = "Создаёт тестовые данные для проверки админки"

    def handle(self, *args, **options):
        self.stdout.write("Создание тестовых данных...")

        # --- Пользователи ---
        users_data = [
            {"username": "admin", "role": "client", "is_superuser": True, "is_staff": True},
            {"username": "admin_demo", "role": "admin", "is_staff": True},
            {"username": "agent1", "role": "agent"},
            {"username": "agent_demo", "role": "agent"},
            {"username": "client1", "role": "client"},
            {"username": "client_demo", "role": "client"},
            {"username": "admin1", "role": "client"},
            {"username": "admin2", "role": "client"},
        ]
        
        for user_data in users_data:
            username = user_data.pop("username")
            user, created = User.objects.get_or_create(username=username, defaults=user_data)
            user.set_password("test1234")
            user.save()

        # --- Страны ---
        countries_data = [
            "Турция", "Египет", "Таиланд", "ОАЭ", "Шри-Ланка",
            "Мальдивы", "Мексика", "Куба", "Греция", "Италия", "Доминикана",
        ]
        countries = {}
        for name in countries_data:
            countries[name], _ = Country.objects.get_or_create(name=name)

        # --- Отели ---
        hotels_data = [
            ("Rixos Premium 5", 5, "Турция"),
            ("Maxx Royal 5", 5, "Турция"),
            ("Hilton Sharm Beach", 5, "Египет"),
            ("Sossana Beach", 4, "Египет"),
            ("Banyan Tree Phuket", 5, "Таиланд"),
            ("Centara Grand", 5, "Таиланд"),
            ("Atlantis The Palm", 5, "ОАЭ"),
            ("Jumeirah Al Naseem", 5, "ОАЭ"),
            ("Baan Samui Resort", 4, "Таиланд"),
            ("Sunrise Albatros", 5, "Египет"),
            ("Barcelo Puerto Plata", 5, "Доминикана"),
            ("Iberostar Grand", 5, "Куба"),
            ("Costa Navarino", 5, "Греция"),
            ("Belmond Hotel", 5, "Италия"),
        ]
        hotels = {}
        for name, stars, country_name in hotels_data:
            hotels[name], _ = Hotel.objects.get_or_create(
                name=name,
                defaults={"stars": stars, "country": countries[country_name]},
            )

        # --- Типы питания ---
        meals_data = [
            "Завтрак", "Полупансион", "Полный пансион",
            "Всё включено", "Ультра всё включено",
        ]
        meals = {}
        for name in meals_data:
            meals[name], _ = MealType.objects.get_or_create(name=name)

        # --- Туры ---
        tours_data = [
            {
                "title": "Анталья — Rixos Premium",
                "country": countries["Турция"],
                "hotel": hotels["Rixos Premium 5"],
                "meal": meals["Ультра всё включено"],
                "price": 89990,
                "from": date(2026, 6, 1),
                "to": date(2026, 9, 30),
                "active": True,
            },
            {
                "title": "Анталья — Maxx Royal",
                "country": countries["Турция"],
                "hotel": hotels["Maxx Royal 5"],
                "meal": meals["Всё включено"],
                "price": 105000,
                "from": date(2026, 6, 15),
                "to": date(2026, 10, 15),
                "active": True,
            },
            {
                "title": "Хургада — Hilton Sharm Beach",
                "country": countries["Египет"],
                "hotel": hotels["Hilton Sharm Beach"],
                "meal": meals["Ультра всё включено"],
                "price": 65000,
                "from": date(2026, 7, 1),
                "to": date(2026, 10, 31),
                "active": True,
            },
            {
                "title": "Шарм-эль-Шейх — Sossana Beach",
                "country": countries["Египет"],
                "hotel": hotels["Sossana Beach"],
                "meal": meals["Всё включено"],
                "price": 48000,
                "from": date(2026, 8, 1),
                "to": date(2026, 11, 30),
                "active": True,
            },
            {
                "title": "Пхукет — Banyan Tree",
                "country": countries["Таиланд"],
                "hotel": hotels["Banyan Tree Phuket"],
                "meal": meals["Завтрак"],
                "price": 120000,
                "from": date(2026, 11, 1),
                "to": date(2027, 3, 31),
                "active": True,
            },
            {
                "title": "Пхукет — Centara Grand",
                "country": countries["Таиланд"],
                "hotel": hotels["Centara Grand"],
                "meal": meals["Полупансион"],
                "price": 95000,
                "from": date(2026, 10, 1),
                "to": date(2027, 4, 30),
                "active": True,
            },
            {
                "title": "Дубай — Atlantis The Palm",
                "country": countries["ОАЭ"],
                "hotel": hotels["Atlantis The Palm"],
                "meal": meals["Полупансион"],
                "price": 150000,
                "from": date(2026, 12, 1),
                "to": date(2027, 4, 30),
                "active": True,
            },
            {
                "title": "Дубай — Jumeirah Al Naseem",
                "country": countries["ОАЭ"],
                "hotel": hotels["Jumeirah Al Naseem"],
                "meal": meals["Завтрак"],
                "price": 135000,
                "from": date(2026, 11, 15),
                "to": date(2027, 3, 31),
                "active": True,
            },
            {
                "title": "Курорт — Sunrise Albatros",
                "country": countries["Египет"],
                "hotel": hotels["Sunrise Albatros"],
                "meal": meals["Всё включено"],
                "price": 52000,
                "from": date(2026, 9, 1),
                "to": date(2026, 12, 31),
                "active": True,
            },
            {
                "title": "Курорт — Barcelo Puerto Plata",
                "country": countries["Доминикана"],
                "hotel": hotels["Barcelo Puerto Plata"],
                "meal": meals["Ультра всё включено"],
                "price": 180000,
                "from": date(2026, 12, 15),
                "to": date(2027, 4, 15),
                "active": True,
            },
            {
                "title": "Куба — Iberostar Grand",
                "country": countries["Куба"],
                "hotel": hotels["Iberostar Grand"],
                "meal": meals["Всё включено"],
                "price": 165000,
                "from": date(2026, 12, 20),
                "to": date(2027, 3, 20),
                "active": True,
            },
            {
                "title": "Греция — Costa Navarino",
                "country": countries["Греция"],
                "hotel": hotels["Costa Navarino"],
                "meal": meals["Полупансион"],
                "price": 110000,
                "from": date(2026, 5, 1),
                "to": date(2026, 10, 31),
                "active": True,
            },
            {
                "title": "Италия — Belmond Hotel",
                "country": countries["Италия"],
                "hotel": hotels["Belmond Hotel"],
                "meal": meals["Завтрак"],
                "price": 145000,
                "from": date(2026, 6, 1),
                "to": date(2026, 9, 30),
                "active": True,
            },
            {
                "title": "Самуи — Baan Samui Resort",
                "country": countries["Таиланд"],
                "hotel": hotels["Baan Samui Resort"],
                "meal": meals["Полный пансион"],
                "price": 88000,
                "from": date(2026, 11, 1),
                "to": date(2027, 4, 30),
                "active": True,
            },
        ]

        created_count = 0
        agent = User.objects.get(username="agent1")
        for data in tours_data:
            tour, created = Tour.objects.get_or_create(
                title=data["title"],
                defaults={
                    "country": data["country"],
                    "hotel": data["hotel"],
                    "meal_type": data["meal"],
                    "price": data["price"],
                    "available_from": data["from"],
                    "available_to": data["to"],
                    "is_active": data["active"],
                    "created_by": agent,
                },
            )
            if created:
                created_count += 1

        self.stdout.write(self.style.SUCCESS(
            "Тестовые данные созданы! (создано туров: %d)" % created_count
        ))
        self.stdout.write("  Стран: %d" % Country.objects.count())
        self.stdout.write("  Отелей: %d" % Hotel.objects.count())
        self.stdout.write("  Туров: %d" % Tour.objects.count())
