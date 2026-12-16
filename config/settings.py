"""Réglages Django de Miel v2.

Toutes les valeurs sensibles viennent des variables d'environnement
(voir .env.example). En local, sans variable, le projet tourne avec SQLite,
une couche Channels en mémoire et Celery en mode « eager ».
"""
from pathlib import Path
import os

import dj_database_url

BASE_DIR = Path(__file__).resolve().parent.parent

# En local : lit le fichier .env à la racine du projet (sur Railway, les variables du service suffisent).
try:
    from dotenv import load_dotenv
    load_dotenv(BASE_DIR / ".env")
except ImportError:
    pass


def env_bool(name, default=False):
    return os.environ.get(name, str(default)).lower() in ("1", "true", "yes", "on")


# Numéro de version (fichier VERSION à la racine, mis à jour à chaque version publiée)
try:
    MIEL_VERSION = (BASE_DIR / "VERSION").read_text().strip()
except OSError:
    MIEL_VERSION = "dev"

SECRET_KEY = os.environ.get("SECRET_KEY", "dev-insecure-change-me")
DEBUG = env_bool("DEBUG", True)
ALLOWED_HOSTS = [h.strip() for h in os.environ.get("ALLOWED_HOSTS", "localhost,127.0.0.1,.railway.app,.up.railway.app").split(",") if h.strip()]
CSRF_TRUSTED_ORIGINS = [o.strip() for o in os.environ.get("CSRF_TRUSTED_ORIGINS", "https://*.railway.app,https://*.up.railway.app").split(",") if o.strip()]
SITE_URL = os.environ.get("SITE_URL", "http://localhost:8000").rstrip("/")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "whitenoise.runserver_nostatic",
    "django.contrib.staticfiles",
    "channels",
    "events",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "events.views_public.NoIndexMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.template.context_processors.i18n",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "events.context_processors.miel_theme",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

DATABASES = {
    "default": dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}", conn_max_age=600
    )
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
]

# ---------------------------------------------------------------------------
# Langues : i18n Django (plus de Google Translate).
# Le lingala n'est pas livré avec Django : on le déclare dans LANG_INFO.
# ---------------------------------------------------------------------------
LANGUAGE_CODE = "fr"
LANGUAGES = [
    ("fr", "Français"),
    ("en", "English"),
    ("it", "Italiano"),
    ("ln", "Lingála"),
    ("zh", "中文"),
    ("sw", "Kiswahili"),
    ("ja", "日本語"),
    ("es", "Español"),
    ("pt", "Português"),
]
EXTRA_LANG_INFO = {
    "ln": {"bidi": False, "code": "ln", "name": "Lingala", "name_local": "Lingála"},
    # Chinois simplifié sous le code court « zh » (Django connaît zh-hans)
    "zh": {"bidi": False, "code": "zh", "name": "Chinese", "name_local": "中文"},
}
import django.conf.locale  # noqa: E402

django.conf.locale.LANG_INFO.update(EXTRA_LANG_INFO)
LOCALE_PATHS = [BASE_DIR / "locale"]
TIME_ZONE = os.environ.get("TIME_ZONE", "Europe/Rome")
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]
# Fichiers envoyés (photos, logos, MP3) : dans un bucket S3 (Railway Bucket, R2…) si BUCKET est réglé,
# sinon sur le disque (développement). Sur Railway, le disque du conteneur est effacé à chaque déploiement.
# Variables (noms donnés par Railway) : BUCKET, ENDPOINT, ACCESS_KEY_ID, SECRET_ACCESS_KEY, REGION ;
# les noms AWS_* classiques marchent aussi. Bucket privé : les liens sont signés et valables S3_URL_HOURS heures.
def _env(*names, default=""):
    for n in names:
        v = os.environ.get(n, "").strip()
        if v:
            return v
    return default


S3_BUCKET = _env("BUCKET", "AWS_STORAGE_BUCKET_NAME", "AWS_S3_BUCKET_NAME")
if S3_BUCKET:
    _media = {"BACKEND": "storages.backends.s3.S3Storage", "OPTIONS": {
        "bucket_name": S3_BUCKET,
        "endpoint_url": _env("ENDPOINT", "AWS_S3_ENDPOINT_URL", "AWS_ENDPOINT_URL") or None,
        "access_key": _env("ACCESS_KEY_ID", "AWS_ACCESS_KEY_ID"),
        "secret_key": _env("SECRET_ACCESS_KEY", "AWS_SECRET_ACCESS_KEY"),
        "region_name": _env("REGION", "AWS_S3_REGION_NAME", "AWS_DEFAULT_REGION", default="auto"),
        "addressing_style": _env("S3_ADDRESSING_STYLE", default="virtual"),
        "signature_version": "s3v4",
        "default_acl": None,
        "querystring_auth": True,
        "querystring_expire": int(_env("S3_URL_HOURS", default="24")) * 3600,
        "file_overwrite": False,
    }}
else:
    _media = {"BACKEND": "django.core.files.storage.FileSystemStorage"}
STORAGES = {
    "default": _media,
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage" if not DEBUG else "django.contrib.staticfiles.storage.StaticFilesStorage"},
}
MEDIA_URL = "/media/"
MEDIA_ROOT = Path(os.environ.get("MEDIA_ROOT", BASE_DIR / "media"))
DATA_UPLOAD_MAX_MEMORY_SIZE = 15 * 1024 * 1024
FILE_UPLOAD_MAX_MEMORY_SIZE = 15 * 1024 * 1024

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "home"
LOGOUT_REDIRECT_URL = "login"

# ---------------------------------------------------------------------------
# Temps réel (Channels) : Redis en production, mémoire en local.
# ---------------------------------------------------------------------------
REDIS_URL = os.environ.get("REDIS_URL", "")
if REDIS_URL:
    CHANNEL_LAYERS = {"default": {"BACKEND": "channels_redis.core.RedisChannelLayer", "CONFIG": {"hosts": [REDIS_URL]}}}
else:
    CHANNEL_LAYERS = {"default": {"BACKEND": "channels.layers.InMemoryChannelLayer"}}

# ---------------------------------------------------------------------------
# Celery (Alerter) : rappels planifiés.
# ---------------------------------------------------------------------------
CELERY_BROKER_URL = REDIS_URL or "memory://"
CELERY_RESULT_BACKEND = None
CELERY_TASK_ALWAYS_EAGER = not bool(REDIS_URL)
CELERY_TIMEZONE = TIME_ZONE
CELERY_BEAT_SCHEDULE = {
    "alerter-quotidien": {"task": "events.tasks.run_daily_alerter", "schedule": 60 * 60 * 6},
    "moments-photos": {"task": "events.tasks.check_moment_media", "schedule": 60 * 5},
}

# ---------------------------------------------------------------------------
# E-mail, Telegram, WhatsApp
# ---------------------------------------------------------------------------
# Par défaut : réglages de la page « Configuration de Miel » (admin), sinon ceux ci-dessous ; console si aucun serveur
EMAIL_BACKEND = os.environ.get("EMAIL_BACKEND", "events.mail.ConfigEmailBackend")
EMAIL_HOST = os.environ.get("EMAIL_HOST", "")
EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "587"))
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = env_bool("EMAIL_USE_TLS", True)
DEFAULT_FROM_EMAIL = os.environ.get("DEFAULT_FROM_EMAIL", "Miel <no-reply@miel.app>")
# Brevo (API HTTPS) : prioritaire sur le SMTP quand la clé est réglée. Sur Railway Hobby, le SMTP est bloqué.
BREVO_API_KEY = os.environ.get("BREVO_API_KEY", "")
ANYMAIL = {"BREVO_API_KEY": BREVO_API_KEY}
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_BOT_USERNAME = os.environ.get("TELEGRAM_BOT_USERNAME", "").lstrip("@")  # pour le lien « Ajouter à un groupe »
TELEGRAM_WEBHOOK_SECRET = os.environ.get("TELEGRAM_WEBHOOK_SECRET", "")
# WhatsApp Business API : préparé, désactivé tant que les identifiants ne sont pas fournis.
WHATSAPP_TOKEN = os.environ.get("WHATSAPP_TOKEN", "")
WHATSAPP_PHONE_ID = os.environ.get("WHATSAPP_PHONE_ID", "")
# Assistant IA et GIF (réglables aussi dans la page Configuration de l'admin)
AI_ENABLED = env_bool("AI_ENABLED", False)
AI_API_KEY = os.environ.get("AI_API_KEY", "")
AI_MODEL = os.environ.get("AI_MODEL", "claude-haiku-5-5")
AI_DAILY_LIMIT = int(os.environ.get("AI_DAILY_LIMIT", "30"))

# Planificateur intégré (events/scheduler.py) : les visites du site déclenchent les tâches de fond dues.
# Mettre SCHEDULER_ON_REQUEST=0 si une commande `run_scheduler` tourne en permanence à côté.
import sys as _sys  # noqa: E402
SCHEDULER_ON_REQUEST = os.environ.get("SCHEDULER_ON_REQUEST", "1") == "1" and "test" not in _sys.argv
GIPHY_API_KEY = os.environ.get("GIPHY_API_KEY", "")

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    # Les tokens de bot sont masqués dans tous les journaux (erreurs réseau, tracebacks)
    "filters": {"redact": {"()": "events.redact.RedactSecretsFilter"}},
    "handlers": {"console": {"class": "logging.StreamHandler", "filters": ["redact"]}},
    "root": {"handlers": ["console"], "level": "INFO"},
}

# En local (DEBUG), WhiteNoise lit directement static/ sans collectstatic.
WHITENOISE_USE_FINDERS = DEBUG
WHITENOISE_AUTOREFRESH = DEBUG


# Offres : tant que le paiement en ligne n'existe pas, un achat reste « en attente » jusqu'à ce qu'un admin le marque payé.
# MIEL_DEMO_PAYMENTS=1 : démonstration, l'achat est appliqué tout de suite (activé par défaut en DEBUG).
MIEL_DEMO_PAYMENTS = env_bool("MIEL_DEMO_PAYMENTS", DEBUG)
