import os
import sys
import django

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from catalog.models import Tour

image_map = [
    ("Турция", "Rixos Premium", "antalya_rixos.jpg"),
    ("Египет", "Hilton Sharm", "sharm_sossana.jpg"),
    ("Таиланд", "Banyan Tree", "phuket_banyan.jpg"),
    ("ОАЭ", "Atlantis", "dubai_atlantis.jpg"),
    ("Турция", "Maxx Royal", "antalya_maxx_royal.jpg"),
    ("Египет", "Sossana", "sharm_sossana.jpg"),
    ("Таиланд", "Centara", "phuket_centara.jpg"),
    ("ОАЭ", "Jumeirah", "dubai_jumeriah.jpg"),
    ("Турция", "Sunrise Albatros", "sunrise_albatros.jpg"),
    ("Куба", "Barcelo", "barcelo.jpg"),
    ("Доминикана", "Iberostar", "cuba_iberostar.jpg"),
    ("Греция", "Costa", "grecia_costa.jpg"),
    ("Италия", "Belmond", "italia_belmond.jpg"),
    ("Таиланд", "Baan Samui", "samui_baan.jpg"),
]

count = 0
for tour in Tour.objects.all():
    assigned = False
    for country_name, hotel_pattern, img_file in image_map:
        if tour.country.name == country_name and hotel_pattern in tour.hotel.name:
            tour.image.name = "images/" + img_file
            tour.save(update_fields=["image"])
            print(f"  {tour.pk}: {tour.title} -> {img_file}")
            count += 1
            assigned = True
            break
    if not assigned:
        print(f"  {tour.pk}: {tour.title} -> NO MATCH ({tour.country.name} - {tour.hotel.name})")

print(f"\nAssigned images: {count}")
