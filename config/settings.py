"""
Django settings for the project.

See the documentation:
https://docs.djangoproject.com/en/4.2/ref/settings/
"""

from pathlib import Path

# =============================================================================
# Базовые пути проекта
# =============================================================================
# BASE_DIR — корневая директория проекта (родительская для config/)
BASE_DIR = Path(__file__).resolve().parent.parent

# =============================================================================
# Конфиденциальные данные через python-decouple (из .env)
# =============================================================================
# SECRET_KEY — секретный ключ считывается из .env.
# Не храните реальный ключ в репозитории!
from decouple import config

SECRET_KEY = config("SECRET_KEY")

# DEBUG — режим отладки. В production должен быть False
DEBUG = config("DEBUG", default=True, cast=bool)

# ALLOWED_HOSTS — список допустимых хостов.
# При DEBUG=True Django разрешает все хосты автоматически.
ALLOWED_HOSTS = []

# =============================================================================
# Подключённые приложения (apps)
# =============================================================================
INSTALLED_APPS = [
    # Встроенные приложения Django
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Наши приложения
    "accounts",
    "catalog",
    "booking",
    "adminpanel",
    "core",
]

# =============================================================================
# Middleware (прослойки обработки запросов)
# =============================================================================
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

# =============================================================================
# URL-конфигурация и шаблоны
# =============================================================================
ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        # Папка templates/ в корне проекта — общие шаблоны для всех приложений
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

# =============================================================================
# База данных
# =============================================================================
# SQLite — подходит для учебной версии проекта.
# В production будет PostgreSQL (по заданию).
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

# =============================================================================
# Проверка паролей
# =============================================================================
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

# =============================================================================
# Международный контент: язык и часовой пояс
# =============================================================================
LANGUAGE_CODE = "ru-ru"
TIME_ZONE = "Europe/Moscow"
USE_I18N = True
USE_TZ = True

# =============================================================================
# Статические файлы (CSS, JS, изображения)
# =============================================================================
STATIC_URL = "static/"

# =============================================================================
# Поле первичного ключа по умолчанию
# =============================================================================
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# =============================================================================
# Кастомная модель пользователя
# =============================================================================
# Указываем, что основной моделью пользователей является User из приложения accounts.
# Это нужно ДО первой миграции, чтобы Django использовала нашу модель вместо стандартной.
AUTH_USER_MODEL = "accounts.User"

# =============================================================================
# Настройки аутентификации
# =============================================================================
# URL-адрес, на который перенаправляет неавторизованный пользователь.
# Имя URL-шаблона: accounts:login → accounts/urls.py
LOGIN_URL = "accounts:login"

# Куда перенаправлять после успешного входа.
LOGIN_REDIRECT_URL = "home"

# Куда перенаправлять после выхода.
LOGOUT_REDIRECT_URL = "home"
