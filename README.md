# TurFirm — туристическое веб-приложение

Django-приложение для туристического агентства с каталогом туров, блогом, системой бронирования и чат-ботом.

## 🚀 Быстрый старт

### Локальная разработка

```bash
# 1. Клонируйте репозиторий
git clone <repo-url>
cd veb-prilojenie-dlya-turisticheskoi-firmy

# 2. Создайте виртуальное окружение
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# 3. Установите зависимости
pip install -r requirements.txt

# 4. Создайте .env файл
copy .env.example .env  # Windows
# cp .env.example .env  # Linux/Mac

# 5. Примените миграции
python manage.py migrate

# 6. Создайте суперпользователя
python manage.py createsuperuser

# 7. Запустите сервер
python manage.py runserver
```

Откройте http://127.0.0.1:8000/

### Данные для входа

| Роль | Логин | Пароль |
|------|-------|--------|
| Клиент | client_demo | client123 |
| Агент | agent_demo | agent123 |
| Админ | admin_demo | admin123 |

## 📋 Функционал

- ✅ Каталог туров с фильтрами и поиском
- ✅ Система бронирования с фейковой оплатой
- ✅ Блог со статьями по странам
- ✅ Личный кабинет с 3 ролями (client, agent, admin)
- ✅ Чат-бот с 15 категориями вопросов
- ✅ Форма обратной связи с SMTP-уведомлениями
- ✅ Тёмная тема с переключателем
- ✅ Адаптивный дизайн (ноутбук, планшет, смартфон)
- ✅ Загрузка ваучеров (.pdf, .docx)

## 🌐 Развёртывание на Render

### Шаг 1: Подготовка

1. Зарегистрируйтесь на [render.com](https://render.com)
2. Подключите ваш GitHub-репозиторий
3. Убедитесь, что `render.yaml` и `requirements.txt` в корне проекта

### Шаг 2: Создание сервиса

1. Нажмите **New** → **Web Service**
2. Выберите ваш репозиторий
3. Настройте:
   - **Name:** turfirm
   - **Environment:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn config.wsgi:application`

### Шаг 3: Переменные окружения

Добавьте в Render Environment Variables:

```
DEBUG=false
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=turfirm.onrender.com
SECURE_SSL_REDIRECT=true
SESSION_COOKIE_SECURE=true
CSRF_COOKIE_SECURE=true
```

### Шаг 4: База данных

1. В разделе **Account Settings** → **New PostgreSQL Database**
2. Создайте базу `turfirm-db`
3. Скопируйте URL подключения
4. Добавьте переменные:
   - `DB_NAME` — имя базы
   - `DB_USER` — пользователь
   - `DB_PASSWORD` — пароль
   - `DB_HOST` — хост (из URL)

### Шаг 5: Деплой

1. Нажмите **Create Web Service**
2. Дождитесь завершения деплоя (2-5 минут)
3. Ваш сайт доступен по URL: `https://turfirm.onrender.com`

### Автоматический деплой через render.yaml

Если используете `render.yaml`:

1. Создайте сервис в Render
2. Подключите репозиторий
3. Render автоматически прочитает `render.yaml` и настроит всё сам

## 📁 Структура проекта

```
veb-prilojenie-dlya-turisticheskoi-firmy/
├── config/              # Настройки Django
│   ├── settings.py      # Основные настройки
│   ├── urls.py          # URL-маршруты
│   └── wsgi.py          # WSGI-конфигурация
├── accounts/            # Аутентификация
├── catalog/             # Каталог туров
├── booking/             # Система бронирования
├── blog/                # Блог
├── core/                # Главная страница, обратная связь
├── adminpanel/          # Админ-панель
├── templates/           # HTML-шаблоны
├── static/              # Статические файлы
│   ├── css/
│   └── js/
├── requirements.txt     # Зависимости Python
├── render.yaml          # Конфигурация Render
├── Procfile             # Команда запуска
└── gunicorn.conf.py     # Настройки Gunicorn
```

## 🧪 Тесты

```bash
python manage.py test
```

Все 63 теста проходят успешно.

## 🛠 Стек технологий

- **Backend:** Python 3.13, Django 4.2
- **Database:** PostgreSQL (production), SQLite (development)
- **Frontend:** HTML5, CSS3, JavaScript, Bootstrap 5
- **Deployment:** Render, Gunicorn
- **Email:** SMTP (настраивается через .env)

## 📝 Лицензия

Учебный проект.
