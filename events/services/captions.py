"""Sous-titres en direct : l'écran géant transcrit ce qui est dit au micro (reconnaissance vocale du navigateur)
et l'organisateur connecté les partage aux téléphones des invités (mur des vœux).

Les phrases sont gardées en mémoire quelques minutes seulement (cache), jamais dans la base.
"""
import time

from django.core.cache import cache

KEEP = 12          # phrases gardées
FRESH = 120        # secondes : au-delà, les sous-titres ne sont plus « en direct »


def _key(event):
    return f"miel:captions:{event.id}"


def push(event, text):
    lines = cache.get(_key(event)) or []
    last = lines[-1]["id"] if lines else 0
    line = {"id": last + 1, "text": text[:300], "at": time.time()}
    lines = (lines + [line])[-KEEP:]
    cache.set(_key(event), lines, 600)
    return line


def recent(event):
    now = time.time()
    return [x for x in (cache.get(_key(event)) or []) if now - x["at"] < FRESH]
