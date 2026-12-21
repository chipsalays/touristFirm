import os
import sys
import django

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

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
        print(f"✅ Создан: {data['username']} / test1234")
    else:
        print(f"⏭️ Уже существует: {data['username']}")

print(f"\nВсего создано: {created} пользователей")
