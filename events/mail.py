"""Envoi des e-mails avec les réglages de la page « Configuration de Miel » (sinon ceux du .env).

Sans serveur SMTP réglé nulle part, les e-mails s'affichent dans la console (comme avant).
"""
from django.conf import settings
from django.core.mail.backends.console import EmailBackend as ConsoleBackend
from django.core.mail.backends.smtp import EmailBackend as SMTPBackend

from events.config import cfg


class ConfigEmailBackend:
    def __init__(self, fail_silently=False, **kwargs):
        host = cfg("EMAIL_HOST")
        if host:
            tls = cfg("EMAIL_USE_TLS")
            self.backend = SMTPBackend(host=host, port=int(cfg("EMAIL_PORT") or 587), username=cfg("EMAIL_HOST_USER"),
                                       password=cfg("EMAIL_HOST_PASSWORD"), use_tls=bool(True if tls is None else tls),
                                       fail_silently=fail_silently, timeout=20)
        else:
            self.backend = ConsoleBackend(fail_silently=fail_silently)
        self.sender = cfg("DEFAULT_FROM_EMAIL")

    def open(self):
        return self.backend.open()

    def close(self):
        return self.backend.close()

    def send_messages(self, messages):
        for m in messages:  # expéditeur par défaut → celui de la page Configuration
            if self.sender and m.from_email in (None, "", settings.DEFAULT_FROM_EMAIL):
                m.from_email = self.sender
        return self.backend.send_messages(messages)

    def __enter__(self):
        self.open()
        return self

    def __exit__(self, *exc):
        self.close()
