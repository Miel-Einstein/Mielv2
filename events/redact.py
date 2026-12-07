"""Masque les secrets (tokens de bot Telegram) dans les messages d'erreur et les journaux.

Les adresses de l'API Telegram contiennent le token du bot : /bot123456789:ABC…/sendMessage.
Une erreur réseau affiche cette adresse en entier ; on la masque partout avant qu'elle soit écrite.
"""
import logging
import re

BOT_TOKEN_RE = re.compile(r"(\d{6,12}):[A-Za-z0-9_-]{30,}")


def redact(text):
    """Remplace « 8814429057:AAH… » par « 8814…:•••• »."""
    return BOT_TOKEN_RE.sub(lambda m: m.group(1)[:4] + "…:••••", str(text))


class RedactSecretsFilter(logging.Filter):
    """Filtre de journalisation : aucun token de bot n'arrive dans les logs (ni dans les tracebacks)."""

    def filter(self, record):
        try:
            msg = record.getMessage()
        except Exception:  # message mal formé : on le laisse passer tel quel
            return True
        clean = redact(msg)
        if record.exc_info:
            import traceback
            clean += "\n" + redact("".join(traceback.format_exception(*record.exc_info)))
            record.exc_info, record.exc_text = None, None
        record.msg, record.args = clean, ()
        return True
