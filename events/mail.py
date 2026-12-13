"""Envoi des e-mails de Miel.

Ordre : 1) Brevo par son API HTTPS si BREVO_API_KEY est réglée (obligatoire sur Railway Hobby, où le SMTP est bloqué) ;
2) sinon le serveur SMTP de la page « Configuration de Miel » (ou du .env) ;
3) sinon les e-mails s'affichent dans la console (développement).
"""
from django.conf import settings
from django.core.mail.backends.console import EmailBackend as ConsoleBackend
from django.core.mail.backends.smtp import EmailBackend as SMTPBackend

from events.config import cfg


class ConfigEmailBackend:
    def __init__(self, fail_silently=False, **kwargs):
        host = cfg("EMAIL_HOST")
        brevo = (getattr(settings, "BREVO_API_KEY", "") or "").strip()
        if brevo:
            from anymail.backends.brevo import EmailBackend as BrevoBackend
            self.backend = BrevoBackend(fail_silently=fail_silently, api_key=brevo)
        elif host:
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
