web:       gunicorn cabot.wsgi:application --config gunicorn.conf
celery:    celery -A cabot worker --loglevel=INFO --concurrency=16 -Ofair
beat:      celery -A cabot beat --loglevel=INFO
