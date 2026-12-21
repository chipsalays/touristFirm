from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()


class Command(BaseCommand):
    help = "Создаёт тестовых пользователей при деплое"

    def handle(self, *args, **options):
        users_data = [
            {"username": "admin", "email": "admin@tourfirm.ru", "role": "client", "is_superuser": True, "is_staff": True},
            {"username": "admin_demo", "email": "admin@tourfirm.ru", "role": "admin", "is_staff": True},
            {"username": "agent1", "email": "", "role": "agent"},
            {"username": "agent_demo", "email": "agent@tourfirm.ru", "role": "agent"},
            {"username": "client1", "email": "", "role": "client"},
            {"username": "client_demo", "email": "client@tourfirm.ru", "role": "client"},
            {"username": "admin1", "email": "dolbaebbarabare@gmail.com", "role": "client"},
            {"username": "admin2", "email": "dolbaebbarabare@gmail.com", "role": "client"},
        ]

        created = 0
        for data in users_data:
            email = data.pop("email") or None
            user, is_created = User.objects.get_or_create(
                username=data["username"],
                defaults={**data, "email": email}
            )
            if is_created:
                user.set_password("test1234")
                user.save()
                created += 1
                self.stdout.write(self.style.SUCCESS(f"✅ Создан: {data['username']} / test1234"))
            else:
                self.stdout.write(f"⏭️ Уже существует: {data['username']}")

        self.stdout.write(self.style.SUCCESS(f"\nВсего создано: {created} пользователей"))
