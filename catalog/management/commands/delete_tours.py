from django.core.management.base import BaseCommand
from catalog.models import Tour


class Command(BaseCommand):
    help = "Удаляет три проблемных тура"

    def handle(self, *args, **options):
        tours_to_delete = [
            "Анталья — Rixos Premium",
            "Анталья — Maxx Royal",
            "Курорт — Sunrise Albatros",
        ]

        deleted = 0
        for title in tours_to_delete:
            tour = Tour.objects.filter(title=title).first()
            if tour:
                tour.delete()
                deleted += 1
                self.stdout.write(self.style.SUCCESS(f"Удалён тур: {title}"))
            else:
                self.stdout.write(self.style.WARNING(f"Тур не найден: {title}"))

        self.stdout.write(self.style.SUCCESS(f"Всего удалено: {deleted}"))
