import os
import sys
import django

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.core.management import call_command

# Экспортируем данные из SQLite в JSON
print("Экспорт данных из SQLite...")

call_command('dumpdata', 'catalog.Country', '--indent', '2', stdout=open('countries.json', 'w', encoding='utf-8'))
call_command('dumpdata', 'catalog.Hotel', '--indent', '2', stdout=open('hotels.json', 'w', encoding='utf-8'))
call_command('dumpdata', 'catalog.MealType', '--indent', '2', stdout=open('meals.json', 'w', encoding='utf-8'))
call_command('dumpdata', 'catalog.Tour', '--indent', '2', stdout=open('tours.json', 'w', encoding='utf-8'))
call_command('dumpdata', 'blog.Post', '--indent', '2', stdout=open('posts.json', 'w', encoding='utf-8'))
call_command('dumpdata', 'accounts.User', '--indent', '2', stdout=open('users.json', 'w', encoding='utf-8'))

print("Данные экспортированы!")
print("Файлы: countries.json, hotels.json, meals.json, tours.json, posts.json, users.json")
