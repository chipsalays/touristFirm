import os
import sys
import django

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from PIL import Image, ImageDraw
from blog.models import Post
from django.core.files import File

country_colors = {
    "kenia": ("#26A6A6", "#FF6D00"),
    "танзания": ("#4CAF50", "#8BC34A"),
    "юар": ("#FF6D00", "#FFD600"),
    "египет": ("#D4A574", "#8B6914"),
    "марокко": ("#FF6F61", "#4A148C"),
    "эфиопия": ("#4CAF50", "#FFD600"),
    "гана": ("#FF6D00", "#1B5E20"),
    "ботсвана": ("#7986CB", "#FF6D00"),
    "мадагаскар": ("#00BCD4", "#FF9800"),
    "зумбия": ("#2196F3", "#4CAF50"),
}

flags = {
    "kenia": "🇰🇪",
    "танзания": "🇹🇿",
    "юар": "🇿🇦",
    "египет": "🇪🇬",
    "марокко": "🇲🇦",
    "эфиопия": "🇪🇹",
    "гана": "🇬🇭",
    "ботсвана": "🇧🇼",
    "мадагаскар": "🇲🇬",
    "зумбия": "🇿🇲",
}

updated = 0
for country, colors in country_colors.items():
    post = Post.objects.filter(country=country, status="published").first()
    if not post:
        print(f"[!] Нет поста: {country}")
        continue
    if post.image:
        print(f"[x] Уже есть фото: {post.title}")
        continue

    try:
        hex_to_rgb = lambda h: tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
        c1 = hex_to_rgb(colors[0])
        c2 = hex_to_rgb(colors[1])

        img = Image.new("RGB", (800, 400), color=c1)
        draw = ImageDraw.Draw(img)

        # Градиент
        for y in range(400):
            t = y / 399.0
            r = int(c1[0] + (c2[0] - c1[0]) * t)
            g = int(c1[1] + (c2[1] - c1[1]) * t)
            b = int(c1[2] + (c2[2] - c1[2]) * t)
            draw.line([(0, y), (800, y)], fill=(r, g, b))

        # Декоративные круги (белые полупрозрачные через смешение)
        white = (255, 255, 255)
        light1 = tuple(min(c + 80, 255) for c in c1)
        draw.ellipse([100, 50, 300, 250], fill=light1)
        light2 = tuple(min(c + 80, 255) for c in c2)
        draw.ellipse([500, 150, 750, 380], fill=light2)

        # Флаг
        draw.text((350, 170), flags.get(country, "🌍"), fill=white, size=80)

        img.save("temp_blog_img.jpg", "JPEG", quality=90)
        with open("temp_blog_img.jpg", "rb") as f:
            post.image.save(f"blog_{country}.jpg", File(f), save=True)

        print(f"[+] Добавлено: {post.title}")
        updated += 1
    except Exception as e:
        print(f"[!] Ошибка для {country}: {e}")

try:
    os.remove("temp_blog_img.jpg")
except:
    pass

print(f"\nИтого добавлено: {updated}")
