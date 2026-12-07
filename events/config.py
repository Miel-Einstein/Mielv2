"""Lecture des réglages : d'abord la page « Configuration de Miel » (admin), sinon le .env.

    from events.config import cfg
    cfg("TELEGRAM_BOT_TOKEN")

Les valeurs sont gardées en mémoire 30 secondes, et rechargées dès qu'on enregistre dans l'admin.
"""
import time

from django.conf import settings

# nom de réglage → (champ du modèle, secret ?)
FIELDS = {
    "SITE_URL": ("site_url", False),
    "TELEGRAM_BOT_TOKEN": ("telegram_bot_token", True),
    "TELEGRAM_BOT_USERNAME": ("telegram_bot_username", False),
    "TELEGRAM_WEBHOOK_SECRET": ("telegram_webhook_secret", True),
    "EMAIL_HOST": ("email_host", False),
    "EMAIL_PORT": ("email_port", False),
    "EMAIL_USE_TLS": ("email_use_tls", False),
    "EMAIL_HOST_USER": ("email_user", False),
    "EMAIL_HOST_PASSWORD": ("email_password", True),
    "DEFAULT_FROM_EMAIL": ("default_from_email", False),
    "WHATSAPP_TOKEN": ("whatsapp_token", True),
    "WHATSAPP_PHONE_ID": ("whatsapp_phone_id", False),
    "AI_ENABLED": ("ai_enabled", False),
    "AI_API_KEY": ("ai_api_key", True),
    "AI_MODEL": ("ai_model", False),
    "AI_DAILY_LIMIT": ("ai_daily_limit", False),
    "GIPHY_API_KEY": ("giphy_api_key", False),
}
TTL = 30
_cache = {"at": 0.0, "values": None}


def clear():
    _cache["at"], _cache["values"] = 0.0, None


def _load():
    if _cache["values"] is not None and time.monotonic() - _cache["at"] < TTL:
        return _cache["values"]
    values = {}
    try:
        from events.models import SiteConfig
        obj = SiteConfig.objects.filter(pk=1).first()
    except Exception:  # base pas encore migrée (premier démarrage)
        obj = None
    if obj:
        for name, (field, secret) in FIELDS.items():
            v = obj.secret(field) if secret else getattr(obj, field)
            if name == "EMAIL_USE_TLS":  # booléen : toujours pris dans la page si un serveur y est réglé
                values[name] = v if obj.email_host else None
            else:
                values[name] = v
    _cache["values"], _cache["at"] = values, time.monotonic()
    return values


def cfg(name, default=None):
    v = _load().get(name)
    if v not in (None, ""):
        if name in ("SITE_URL",):
            return str(v).rstrip("/")
        if name == "TELEGRAM_BOT_USERNAME":
            return str(v).lstrip("@")
        return v
    return getattr(settings, name, default)


def source(name):
    """« page » si la valeur vient de l'admin, « .env » sinon (pour l'affichage)."""
    return "page" if _load().get(name) not in (None, "") else ".env"
