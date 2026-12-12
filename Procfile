release: python manage.py migrate --noinput && python manage.py sync_content
web: gunicorn diano_portfolio.wsgi:application --log-file -
