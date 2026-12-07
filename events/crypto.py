"""Chiffrement des secrets enregistrés dans la base (page « Configuration de Miel »).

La clé vient de CONFIG_KEY dans le .env. Sans elle, une clé est dérivée de SECRET_KEY : ça marche,
mais changer SECRET_KEY rendrait alors les secrets illisibles (il faudrait les ressaisir).
Générer une clé : python manage.py config_key
"""
import base64
import hashlib
import os

from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings

PREFIX = "enc:v1:"


def key_source():
    return "CONFIG_KEY" if os.environ.get("CONFIG_KEY", "").strip() else "SECRET_KEY"


def _fernet():
    raw = os.environ.get("CONFIG_KEY", "").strip()
    if raw:
        try:
            return Fernet(raw.encode())
        except ValueError:  # clé saisie à la main, pas au format Fernet : on la dérive
            pass
    material = raw or settings.SECRET_KEY
    return Fernet(base64.urlsafe_b64encode(hashlib.sha256(("miel-config:" + material).encode()).digest()))


def new_key():
    return Fernet.generate_key().decode()


def encrypt(value):
    if not value:
        return ""
    return PREFIX + _fernet().encrypt(value.encode()).decode()


def decrypt(stored):
    """Renvoie (valeur, lisible). Une valeur chiffrée avec une autre clé renvoie ("", False)."""
    if not stored:
        return "", True
    if not stored.startswith(PREFIX):  # valeur ancienne en clair
        return stored, True
    try:
        return _fernet().decrypt(stored[len(PREFIX):].encode()).decode(), True
    except InvalidToken:
        return "", False


def mask(value):
    if not value:
        return ""
    tail = value[-4:] if len(value) > 10 else ""
    return "••••••••" + tail
