import os
import sys
import shutil
import django

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from blog.models import Post
from django.conf import settings

static_dir = os.path.join(settings.BASE_DIR, "static", "images")
media_dir = settings.MEDIA_ROOT

updated = 0
deleted = 0

for post in Post.objects.filter(status="published"):
    country = post.country
    filename = f"{country}.jpg"
    src = os.path.join(static_dir, filename)
    
    if not os.path.exists(src):
        print(f"[!] Нет картинки для {country}")
        continue
    
    # Удаляем старую заглушку
    if post.image and os.path.exists(post.image.path):
        try:
            os.remove(post.image.path)
            deleted += 1
        except:
            pass
    
    # Копируем картинку в media
    import datetime
    month_folder = datetime.datetime.now().strftime("%Y/%m")
    dest_dir = os.path.join(media_dir, "blog", "images", month_folder)
    os.makedirs(dest_dir, exist_ok=True)
    
    dest = os.path.join(dest_dir, f"blog_{country}.jpg")
    shutil.copy2(src, dest)
    
    # Обновляем запись
    from django.core.files import File
    post.image.save(f"blog/{month_folder}/blog_{country}.jpg", File(open(dest, "rb")), save=True)
    
    print(f"[+] {post.title} -> {country}")
    updated += 1

print(f"\nИтого: {updated} обновлено, {deleted} удалено")
