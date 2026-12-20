from django.db import models
from django.conf import settings
from django.utils import timezone


class Post(models.Model):
    STATUS_CHOICES = (
        ("draft", "Черновик"),
        ("published", "Опубликовано"),
    )

    COUNTRY_CHOICES = (
        ("turkey", "Турция"),
        ("egypt", "Египет"),
        ("thailand", "Таиланд"),
        ("uae", "ОАЭ"),
        ("srilanka", "Шри-Ланка"),
        ("maldives", "Мальдивы"),
        ("mexico", "Мексика"),
        ("cuba", "Куба"),
        ("greece", "Греция"),
        ("italy", "Италия"),
        ("dominican", "Доминикана"),
    )

    title = models.CharField("Заголовок", max_length=200)
    slug = models.SlugField("URL", max_length=200, unique=True)
    country = models.CharField(
        "Страна",
        max_length=50,
        choices=COUNTRY_CHOICES,
        default="kenia",
    )
    image = models.ImageField(
        "Изображение",
        upload_to="blog/images/%Y/%m/",
        blank=True,
        null=True,
    )
    content = models.TextField("Содержание")
    excerpt = models.TextField("Краткое описание", blank=True)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        verbose_name="Автор",
        related_name="blog_posts",
    )
    status = models.CharField(
        "Статус",
        max_length=10,
        choices=STATUS_CHOICES,
        default="draft",
    )
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)
    updated_at = models.DateTimeField("Дата обновления", auto_now=True)
    published_at = models.DateTimeField("Дата публикации", null=True, blank=True)

    class Meta:
        verbose_name = "Пост блога"
        verbose_name_plural = "Посты блога"
        ordering = ["-published_at"]

    def __str__(self):
        return self.title

    def get_country_display_emoji(self):
        """Возвращает эмодзи-флаг для страны."""
        flags = {
            "turkey": "🇹🇷",
            "egypt": "🇪🇬",
            "thailand": "🇹🇭",
            "uae": "🇦🇪",
            "srilanka": "🇱🇰",
            "maldives": "🇲🇻",
            "mexico": "🇲🇽",
            "cuba": "🇨🇺",
            "greece": "🇬🇷",
            "italy": "🇮🇹",
            "dominican": "🇩🇴",
        }
        return flags.get(self.country, "🌍")

    def save(self, *args, **kwargs):
        if self.status == "published" and not self.published_at:
            self.published_at = timezone.now()
        super().save(*args, **kwargs)
