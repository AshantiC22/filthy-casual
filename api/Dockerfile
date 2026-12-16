# FILTHY CASUAL API: Django + gunicorn. Configure with environment variables (see .env.example).
FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
# pull in Debian security fixes released since the base image was built (Lesson 8 scan: openssl, glibc)
RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/*
# an unprivileged user to run the app (Lesson 8): a bug in the app can't act as root
RUN useradd --create-home --uid 10001 app
WORKDIR /app
# requirements first: this layer stays cached until requirements.txt changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY --chown=app:app . .
RUN DJANGO_DEBUG=0 DJANGO_SECRET_KEY=build-only python manage.py collectstatic --noinput \
 && chown app:app /app
USER app
EXPOSE 8000
# migrate on start so a fresh database is ready; seed_catalog only adds missing products/variants
CMD ["sh", "-c", "python manage.py migrate --noinput && python manage.py seed_catalog && gunicorn config.wsgi:application --bind 0.0.0.0:${PORT:-8000} --workers 3 --access-logfile -"]
