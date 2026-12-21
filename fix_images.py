import os
import sys
import django

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from catalog.models import Tour

# Fix the 3 tours that didn't match
fixes = {
    12: ("Куба", "Iberostar Grand", "cuba_iberostar.jpg"),
    11: ("Доминикана", "Barcelo", "barcelo.jpg"),
    10: ("Египет", "Sunrise Albatros", "sunrise_albatros.jpg"),
}

count = 0
for tour_id, (country_name, hotel_pattern, img_file) in fixes.items():
    tour = Tour.objects.get(pk=tour_id)
    if tour.country.name == country_name and hotel_pattern in tour.hotel.name:
        tour.image.name = "images/" + img_file
        tour.save(update_fields=["image"])
        print(f"  {tour.pk}: {tour.title} -> {img_file}")
        count += 1
    else:
        print(f"  {tour.pk}: FIX FAILED ({tour.country.name} - {tour.hotel.name}) expected ({country_name} - {hotel_pattern})")

print(f"\nFixed: {count}")
