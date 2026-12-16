"""Langues de Miel, à un seul endroit.

code → drapeau, nom dans sa langue, locale du navigateur (dates, voix).
Le swahili se parle dans plusieurs pays : drapeau de la Tanzanie (langue nationale), modifiable ici.
"""
LANGS = [
    ("fr", "🇫🇷", "Français", "fr-FR"),
    ("en", "🇬🇧", "English", "en-GB"),
    ("it", "🇮🇹", "Italiano", "it-IT"),
    ("ln", "🇨🇬", "Lingála", "fr-FR"),
    ("zh", "🇨🇳", "中文", "zh-CN"),
    ("sw", "🇹🇿", "Kiswahili", "sw-TZ"),
    ("ja", "🇯🇵", "日本語", "ja-JP"),
    ("es", "🇪🇸", "Español", "es-ES"),
    ("pt", "🇧🇷", "Português", "pt-BR"),
]
CODES = tuple(c for c, *_ in LANGS)
FLAGS = {c: f for c, f, *_ in LANGS}
NAMES = {c: n for c, _, n, _ in LANGS}
LOCALES = {c: loc for c, *_, loc in LANGS}
CJK = ("zh", "ja")
DJANGO = {"zh": "zh-hans", "pt": "pt-br"}  # code utilisé par Django pour ses propres traductions (mois, jours)


def dj(lang):
    """Code de langue à activer dans Django (le chinois s'appelle « zh-hans » chez Django)."""
    return DJANGO.get(lang, lang)


def flags():
    """[(code, drapeau, nom)] pour les sélecteurs."""
    return [(c, f, n) for c, f, n, _ in LANGS]
