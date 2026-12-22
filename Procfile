web: python manage.py collectstatic --noinput && python manage.py migrate && python manage.py populate_data && python manage.py populate_blog && gunicorn config.wsgi:application --bind 0.0.0.0:$PORT
