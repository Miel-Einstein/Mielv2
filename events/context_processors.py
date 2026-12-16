import json

from events.themes import THEMES, theme_of
from events.languages import flags
from events.ui_i18n import UI_LANGS, ui_lang_for


def miel_theme(request):
    """Palette et langue d'interface de l'organisateur connecté (pages organisateur, connexion, inscription)."""
    user = getattr(request, "user", None)
    return {"app_theme": theme_of(user) if user and user.is_authenticated else "cacao", "app_themes": THEMES,
            "ui_lang": ui_lang_for(request),
            "ui_flags": [f for f in flags() if f[0] in UI_LANGS],
            "miel_langs_json": json.dumps(flags(), ensure_ascii=False),
            "miel_ui_langs_json": json.dumps([f for f in flags() if f[0] in UI_LANGS], ensure_ascii=False)}
