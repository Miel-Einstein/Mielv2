"""Envoi des messages de l'Alerter : e-mail, Telegram, WhatsApp (préparé)."""
import logging

import requests

from events.redact import redact
from django.conf import settings
from django.core.mail import send_mail
from events.config import cfg

log = logging.getLogger(__name__)


def send_email(to, subject, body):
    to = [a for a in (to or []) if a]
    if not to:
        return False
    try:
        send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, to, fail_silently=False)
        return True
    except Exception as exc:  # pragma: no cover - dépend du serveur SMTP
        log.warning("E-mail non envoyé à %s : %s", to, exc)
        return False


def send_telegram(chat_id, text):
    if not (cfg("TELEGRAM_BOT_TOKEN") and chat_id):
        return False
    try:
        r = requests.post(
            f"https://api.telegram.org/bot{cfg("TELEGRAM_BOT_TOKEN")}/sendMessage",
            data={"chat_id": chat_id, "text": text}, timeout=10,
        )
        return r.ok
    except requests.RequestException as exc:  # pragma: no cover
        log.warning("Telegram non envoyé : %s", redact(exc))
        return False


def send_telegram_media(chat_id, file_obj, caption="", is_video=False, name="photo.jpg", content=None):
    """Envoie une photo ou une vidéo du mur des vœux à un groupe ou canal Telegram."""
    if not (cfg("TELEGRAM_BOT_TOKEN") and chat_id):
        return False
    method, field = ("sendVideo", "video") if is_video else ("sendPhoto", "photo")
    if content is None:
        content, name = file_obj.read(), file_obj.name
    try:
        r = requests.post(
            f"https://api.telegram.org/bot{cfg("TELEGRAM_BOT_TOKEN")}/{method}",
            data={"chat_id": chat_id, "caption": caption[:1000]},
            files={field: (name, content)}, timeout=60,
        )
        return r.ok
    except requests.RequestException as exc:  # pragma: no cover
        log.warning("Média Telegram non envoyé : %s", redact(exc))
        return False


def send_whatsapp(number, text):
    """WhatsApp Business API : actif seulement si WHATSAPP_TOKEN est configuré."""
    if not (cfg("WHATSAPP_TOKEN") and cfg("WHATSAPP_PHONE_ID") and number):
        log.info("WhatsApp non configuré : message pour %s mis de côté", number)
        return False
    try:  # pragma: no cover - nécessite un compte Meta validé
        r = requests.post(
            f"https://graph.facebook.com/v20.0/{cfg("WHATSAPP_PHONE_ID")}/messages",
            headers={"Authorization": f"Bearer {cfg("WHATSAPP_TOKEN")}"},
            json={"messaging_product": "whatsapp", "to": number.replace(" ", ""), "type": "text", "text": {"body": text}},
            timeout=10,
        )
        return r.ok
    except requests.RequestException as exc:
        log.warning("WhatsApp non envoyé : %s", exc)
        return False


def notify_contact(contact, subject, text):
    sent = False
    sent |= send_email(contact.emails, subject, text)
    if contact.consent:
        for n in contact.whatsapp_numbers:
            sent |= send_whatsapp(n, text)
    sent |= send_telegram(contact.telegram_chat_id, text)
    return sent


def notify_owner(event, subject, text, url=""):
    """L'organisateur reçoit l'alerte par e-mail, sur Telegram (s'il l'a relié) et dans Miel (cloche + bulle)."""
    owner = event.owner
    sent = send_email([owner.email], subject, text) if owner.email else False
    chat = getattr(getattr(owner, "miel_settings", None), "telegram_chat_id", "")
    if chat:
        sent |= send_telegram(chat, f"🍯 {subject}\n\n{text}")
    try:
        from events.models import Notification
        Notification.objects.create(user=owner, event=event, title=subject[:200], text=text,
                                    url=url or f"/app/e/{event.slug}/?flash=alerter")
    except Exception as exc:  # pragma: no cover
        log.warning("Notification non enregistrée : %s", exc)
    return sent
