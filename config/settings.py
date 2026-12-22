"""
Django settings for the project.

See the documentation:
https://docs.djangoproject.com/en/4.2/ref/settings/
"""

from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent

from decouple import config
import dj_database_url

# Генерируем SECRET_KEY если не задан в окружении
# Жёстко задаём ключ — при каждом запуске os.urandom() генерирует новый ключ,
# из-за чего все сессии становятся невалидными и пользователя выкидывает
SECRET_KEY = config("SECRET_KEY", default="django-insecure-abc123xyz789def456ghi012jkl345mno678pqr901stu234vwx567")
DEBUG = config("DEBUG", default=True, cast=bool)

# Разрешённые хосты
ALLOWED_HOSTS = config("ALLOWED_HOSTS", default="localhost,127.0.0.1,touristfirm.layero.app,touristfirm-master.layero.app").split(",")

# CSRF доверенные origin (для HTTPS-домена хостинга)
CSRF_TRUSTED_ORIGINS = config(
    "CSRF_TRUSTED_ORIGINS",
    default="http://localhost,http://127.0.0.1,https://touristfirm.layero.app,https://touristfirm-master.layero.app"
).split(",")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "accounts",
    "catalog",
    "booking",
    "adminpanel",
    "core",
    "blog",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# Database — SQLite локально, PostgreSQL на хостинге (Layero/Render)
if config("DATABASE_URL", default=""):
    DATABASES = {
        "default": dj_database_url.config(
            config="DATABASE_URL",
            conn_max_age=600,
            ssl_require=True if not DEBUG else False,
        )
    }
elif config("DB_HOST", default="") and config("DB_NAME", default=""):
    # Render/Layero формат: отдельные переменные DB_HOST, DB_NAME, DB_USER, DB_PASSWORD
    db_conn_str = (
        f"postgres://{config('DB_USER')}:{config('DB_PASSWORD')}"
        f"@{config('DB_HOST')}:{config('DB_PORT', default='5432', cast=int)}"
        f"/{config('DB_NAME')}"
    )
    DATABASES = {
        "default": dj_database_url.config(
            default=db_conn_str,
            conn_max_age=600,
            ssl_require=True if not DEBUG else False,
        )
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "ru-ru"
TIME_ZONE = "Europe/Moscow"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"

# Media files
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTH_USER_MODEL = "accounts.User"

LOGIN_URL = "/accounts/login/"
LOGIN_REDIRECT_URL = "core:home"
LOGOUT_REDIRECT_URL = "core:home"

EMAIL_HOST = config("EMAIL_HOST", default="")
EMAIL_PORT = config("EMAIL_PORT", default=2525, cast=int)
EMAIL_HOST_USER = config("EMAIL_HOST_USER", default="")
EMAIL_HOST_PASSWORD = config("EMAIL_HOST_PASSWORD", default="")
EMAIL_USE_TLS = config("EMAIL_USE_TLS", default=True, cast=bool)
DEFAULT_FROM_EMAIL = config("DEFAULT_FROM_EMAIL", default="noreply@tourfirm.local")

# ============================================================================
# SECURITY SETTINGS (Production)
# ============================================================================

# Force HTTPS — отключаем, т.к. Layero сам обрабатывает HTTPS на уровне прокси
SECURE_SSL_REDIRECT = config("SECURE_SSL_REDIRECT", default=False, cast=bool)

# HSTS — отключаем полностью! Он заставляет браузер всегда использовать HTTPS
# даже когда сайт работает по HTTP. Это ломает работу на Layero.
SECURE_HSTS_SECONDS = 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
SECURE_HSTS_PRELOAD = False

# Secure cookie settings — ЖЁСТКО False для HTTP-хостингов
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False

# Additional security headers
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"

# Session settings — critical for authentication
# Используем database-backed сессии — хранятся в БД, а не в cookie браузера
# Cookie-based сессии (signed_cookies) раздували cookie до 4KB лимита,
# из-за чего браузер отбрасывал cookie и пользователя выкидывало из аккаунта
SESSION_ENGINE = "django.contrib.sessions.backends.db"
SESSION_COOKIE_NAME = "sessionid"
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_AGE = 86400  # 24 часа
SESSION_COOKIE_DOMAIN = ".layero.app"  # Работает на всех поддоменах layero.app

# Trust proxy headers for Layero (reverse proxy)
USE_X_FORWARDED_HOST = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
