# FILTHY CASUAL API — Django + gunicorn. Configure with environment variables (see .env.example).
FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN DJANGO_DEBUG=0 DJANGO_SECRET_KEY=build-only python manage.py collectstatic --noinput
EXPOSE 8000
# migrate on start so a fresh database is ready; seed_catalog only adds missing products/variants
CMD ["sh", "-c", "python manage.py migrate --noinput && python manage.py seed_catalog && gunicorn config.wsgi:application --bind 0.0.0.0:${PORT:-8000} --workers 3 --access-logfile -"]
