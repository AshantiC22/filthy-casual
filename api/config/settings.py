"""Django settings for the FILTHY CASUAL API.

Every secret and deployment choice comes from environment variables (see api/.env.example).\nFor local work, api/.env is read automatically; real environment variables take priority.
Nothing secret is committed. Defaults are safe for local development only.
"""
import os
import sys
from pathlib import Path
from urllib.parse import urlparse

BASE_DIR = Path(__file__).resolve().parent.parent


def load_dotenv(path):
    """Read KEY=VALUE lines from a local .env file into the environment.

    Real environment variables always win, so production (where values come
    from Secrets Manager and the task definition) is unaffected. Skipped for
    `manage.py test`, so a developer's .env can't change test results.
    """
    if sys.argv[1:2] == ["test"]:
        return
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip().strip("\"'"))
    except FileNotFoundError:
        pass


load_dotenv(BASE_DIR / ".env")


def env(name, default=None):
    return os.environ.get(name, default)


def env_bool(name, default=False):
    return str(env(name, "1" if default else "0")).lower() in ("1", "true", "yes", "on")


DEBUG = env_bool("DJANGO_DEBUG", True)
SECRET_KEY = env("DJANGO_SECRET_KEY") or ("dev-only-insecure-key" if DEBUG else None)
if not SECRET_KEY:
    raise RuntimeError("Set DJANGO_SECRET_KEY in production.")
ALLOWED_HOSTS = [h.strip() for h in env("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",") if h.strip()]
CSRF_TRUSTED_ORIGINS = [o.strip() for o in env("DJANGO_CSRF_TRUSTED_ORIGINS", "").split(",") if o.strip()]

# The public site URL: Stripe sends shoppers back here after paying.
SITE_URL = env("SITE_URL", "http://localhost:5173").rstrip("/")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "shop",
]

MIDDLEWARE = [
    # First on purpose: the load balancer's health check calls the task by its private IP, which isn't in
    # ALLOWED_HOSTS and isn't HTTPS. This answers /api/health before the host check and the SSL redirect.
    "config.middleware.HealthCheckMiddleware",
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
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {"context_processors": [
            "django.template.context_processors.request",
            "django.contrib.auth.context_processors.auth",
            "django.contrib.messages.context_processors.messages",
        ]},
    },
]
WSGI_APPLICATION = "config.wsgi.application"


def database_from_url(url):
    """postgres://user:pass@host:5432/name -> Django DATABASES entry. SQLite when unset."""
    if not url:
        return {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "db.sqlite3"}
    u = urlparse(url)
    return {"ENGINE": "django.db.backends.postgresql", "NAME": u.path.lstrip("/"), "USER": u.username or "",
            "PASSWORD": u.password or "", "HOST": u.hostname or "", "PORT": str(u.port or 5432),
            "CONN_MAX_AGE": 60, "OPTIONS": {"sslmode": env("DB_SSLMODE", "prefer")}}


def database_from_parts():
    """DB_HOST, DB_NAME, DB_USER, DB_PASSWORD (+ DB_PORT) -> Django DATABASES entry.

    On ECS the password comes straight out of the RDS-managed secret as its own variable,
    so it never has to be pasted into a URL (where characters like @ or / would break it).
    """
    return {"ENGINE": "django.db.backends.postgresql", "NAME": env("DB_NAME", "postgres"), "USER": env("DB_USER", ""),
            "PASSWORD": env("DB_PASSWORD", ""), "HOST": env("DB_HOST"), "PORT": env("DB_PORT", "5432"),
            "CONN_MAX_AGE": 60, "OPTIONS": {"sslmode": env("DB_SSLMODE", "prefer")}}


DATABASES = {"default": database_from_url(env("DATABASE_URL")) if env("DATABASE_URL") or not env("DB_HOST")
             else database_from_parts()}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "America/Chicago"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache", "LOCATION": "fc"}}

# ---- payments (Stripe). Without a secret key the checkout API answers 503, unless DEMO_CHECKOUT is on.
STRIPE_SECRET_KEY = env("STRIPE_SECRET_KEY", "")
STRIPE_WEBHOOK_SECRET = env("STRIPE_WEBHOOK_SECRET", "")
STRIPE_API_VERSION = "2026-11-18.endive"
STRIPE_AUTOMATIC_TAX = env_bool("STRIPE_AUTOMATIC_TAX", False)  # turn on once Stripe Tax registrations exist
DEMO_CHECKOUT = env_bool("DEMO_CHECKOUT", False)  # local/portfolio demo: orders are marked paid with no charge

# ---- shop rules (cents). Kept in one place; the front end shows the same numbers.
FREE_SHIPPING_FROM_CENTS = int(env("FREE_SHIPPING_FROM_CENTS", "10000"))
SHIPPING = {
    "std": {"label": "Standard", "cents": 600, "days": (5, 8), "free_eligible": True},
    "exp": {"label": "Express", "cents": 1500, "days": (2, 3), "free_eligible": False},
}
PROMOS = {"DROP01": 10}  # code -> percent off
MAX_QTY = 10

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = env_bool("SECURE_SSL_REDIRECT", True)
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 60 * 60 * 24 * 30
    SECURE_HSTS_INCLUDE_SUBDOMAINS = env_bool("SECURE_HSTS_INCLUDE_SUBDOMAINS", True)
    SECURE_HSTS_PRELOAD = env_bool("SECURE_HSTS_PRELOAD", False)
    # Preload is a one-way commitment for the whole domain; the owner decides once the domain is final.
    SILENCED_SYSTEM_CHECKS = [] if SECURE_HSTS_PRELOAD else ["security.W021"]
    SECURE_CONTENT_TYPE_NOSNIFF = True

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "loggers": {"shop": {"handlers": ["console"], "level": env("LOG_LEVEL", "INFO")}},
}
