"""Liaison des groupes et canaux Telegram par jeton.

1. Miel génère un jeton de 64 caractères pour chaque événement.
2. L'organisateur ajoute le bot Miel dans son groupe (ou comme administrateur de son canal) et y colle le jeton,
   ou utilise le lien « Ajouter à un groupe » (t.me/<bot>?startgroup=<jeton>).
3. Le bot reçoit le message (webhook ou relève), reconnaît le jeton, enregistre le groupe et répond dans le groupe.
   Il essaie aussi d'effacer le message qui contient le jeton.
Ensuite, chaque photo ou vidéo envoyée depuis le mur des vœux part en direct vers tous les groupes reliés.

Dans les groupes, le bot ne lit un message ordinaire que si son « mode privé » est désactivé
(BotFather → /setprivacy → Disable) ou s'il est administrateur. Le lien « startgroup » marche dans tous les cas.
"""
import logging
import re
import secrets

import requests

from events.redact import redact
from django.conf import settings
from events.config import cfg

log = logging.getLogger(__name__)
TOKEN_RE = re.compile(r"\b[a-f0-9]{64}\b")

LINKED = {
    "fr": "✅ Ce {where} est relié à « {title} » sur Miel. Les photos et vidéos du mur des vœux arriveront ici en direct. 📸",
    "en": "✅ This {where} is now linked to “{title}” on Miel. Photos and videos from the wishes wall will arrive here live. 📸",
    "it": "✅ Questo {where} è collegato a «{title}» su Miel. Le foto e i video del muro degli auguri arriveranno qui in diretta. 📸",
    "ln": "✅ {where} oyo ekangami na « {title} » na Miel. Bililí mpe ba vidéo ya mur ya bilaka ekoya awa mbala moko. 📸",
    "zh": "✅ 此{where}已与 Miel 上的「{title}」关联。祝福墙的照片和视频将实时发送到这里。📸",
    "sw": "✅ {where} hiki sasa kimeunganishwa na «{title}» kwenye Miel. Picha na video kutoka ukuta wa salamu zitafika hapa moja kwa moja. 📸",
    "ja": "✅ この{where}は Miel の「{title}」と連携しました。メッセージウォールの写真や動画がリアルタイムで届きます。📸",
    "es": "✅ Este {where} ya está vinculado a «{title}» en Miel. Las fotos y vídeos del muro de deseos llegarán aquí en directo. 📸",
    "pt": "✅ Este {where} agora está vinculado a “{title}” no Miel. As fotos e vídeos do mural de mensagens vão chegar aqui ao vivo. 📸",
}
WHERE = {"fr": ("groupe", "canal"), "en": ("group", "channel"), "it": ("gruppo", "canale"), "ln": ("lisanga", "canal"),
         "zh": ("群组", "频道"), "sw": ("Kikundi", "Chaneli"), "ja": ("グループ", "チャンネル"), "es": ("grupo", "canal"), "pt": ("grupo", "canal")}


def ensure_token(event):
    if not event.telegram_token:
        event.telegram_token = secrets.token_hex(32)
        event.save(update_fields=["telegram_token"])
    return event.telegram_token


def regenerate_token(event):
    event.telegram_token = secrets.token_hex(32)
    event.save(update_fields=["telegram_token"])
    return event.telegram_token


def api(method, **data):
    if not cfg("TELEGRAM_BOT_TOKEN"):
        return None
    try:
        r = requests.post(f"https://api.telegram.org/bot{cfg("TELEGRAM_BOT_TOKEN")}/{method}", data=data, timeout=10)
        return r.json() if r.ok else None
    except requests.RequestException as exc:  # pragma: no cover
        log.warning("Telegram %s : %s", method, redact(exc))
        return None


# Discussion privée avec le bot : l'organisateur y reçoit ses propres alertes (lien t.me/<bot>?start=u_<jeton>)
OWNER_LINKED = {
    "fr": "✅ C'est fait ! Tu recevras ici les alertes de Miel (rappels, budget, réponses). Pour arrêter : /stop",
    "en": "✅ Done! You'll get Miel's alerts here (reminders, budget, replies). To stop: /stop",
    "it": "✅ Fatto! Riceverai qui gli avvisi di Miel (promemoria, budget, risposte). Per smettere: /stop",
    "ln": "✅ Esili! Okozwa awa ba alerte ya Miel (bokundoli, budget, biyano). Mpo na kotika: /stop",
    "zh": "✅ 完成！你将在这里收到 Miel 的提醒（待办、预算、回复）。如需停止：/stop",
    "sw": "✅ Tayari! Utapokea tahadhari za Miel hapa (vikumbusho, bajeti, majibu). Kusimamisha: /stop",
    "ja": "✅ 完了！Miel のお知らせ（リマインダー、予算、返信）がここに届きます。停止するには：/stop",
    "es": "✅ ¡Hecho! Recibirás aquí las alertas de Miel (recordatorios, presupuesto, respuestas). Para parar: /stop",
    "pt": "✅ Pronto! Você vai receber aqui os alertas do Miel (lembretes, orçamento, respostas). Para parar: /stop",
}
OWNER_STOPPED = {
    "fr": "🔕 D'accord, je n'envoie plus d'alertes ici. Tu peux me relier à nouveau depuis Miel.",
    "en": "🔕 OK, no more alerts here. You can link me again from Miel.",
    "it": "🔕 Va bene, niente più avvisi qui. Puoi ricollegarmi da Miel.",
    "ln": "🔕 Malamu, nakotinda lisusu alerte awa te. Okoki kokangisa ngai lisusu na Miel.",
    "zh": "🔕 好的，这里不再发送提醒。你可以在 Miel 中重新关联。",
    "sw": "🔕 Sawa, sitatuma tahadhari tena hapa. Unaweza kuniunganisha tena kutoka Miel.",
    "ja": "🔕 了解です。ここにはお知らせを送りません。Miel からいつでも再連携できます。",
    "es": "🔕 De acuerdo, ya no envío alertas aquí. Puedes volver a vincularme desde Miel.",
    "pt": "🔕 Tudo bem, não envio mais alertas aqui. Você pode me vincular de novo pelo Miel.",
}
OWNER_UNKNOWN = "🍯 Miel : ce lien a expiré. Ouvre Miel → 🔔 → « Relier mon Telegram » pour en avoir un nouveau. / This link has expired: get a new one in Miel → 🔔."
START_RE = re.compile(r"^/start(?:@\w+)?\s+u_([a-f0-9]{32})\s*$")


def owner_link(user):
    """Lien t.me pour relier le Telegram personnel de l'organisateur (jeton à usage unique)."""
    from events.models import UserSettings
    st, _ = UserSettings.objects.get_or_create(user=user)
    if not st.telegram_link_token:
        st.telegram_link_token = secrets.token_hex(16)
        st.save(update_fields=["telegram_link_token"])
    bot = (cfg("TELEGRAM_BOT_USERNAME") or "").lstrip("@")
    return f"https://t.me/{bot}?start=u_{st.telegram_link_token}" if bot else ""


def owner_unlink(user):
    from events.models import UserSettings
    st, _ = UserSettings.objects.get_or_create(user=user)
    st.telegram_chat_id, st.telegram_link_token = "", secrets.token_hex(16)
    st.save(update_fields=["telegram_chat_id", "telegram_link_token"])


def _handle_private(msg):
    from events.models import UserSettings
    from events.ui_i18n import user_ui_lang
    chat_id, text = str(msg["chat"]["id"]), (msg.get("text") or "").strip()
    m = START_RE.match(text)
    if m:
        st = UserSettings.objects.filter(telegram_link_token=m.group(1)).first()
        if not st:
            api("sendMessage", chat_id=chat_id, text=OWNER_UNKNOWN)
            return None
        st.telegram_chat_id, st.telegram_link_token = chat_id, secrets.token_hex(16)  # le lien ne sert qu'une fois
        st.save(update_fields=["telegram_chat_id", "telegram_link_token"])
        lang = user_ui_lang(st.user)
        api("sendMessage", chat_id=chat_id, text=OWNER_LINKED.get(lang, OWNER_LINKED["fr"]))
        return None
    if text.split("@")[0] == "/stop":
        for st in UserSettings.objects.filter(telegram_chat_id=chat_id):
            st.telegram_chat_id = ""
            st.save(update_fields=["telegram_chat_id"])
            api("sendMessage", chat_id=chat_id, text=OWNER_STOPPED.get(user_ui_lang(st.user), OWNER_STOPPED["fr"]))
    return None


def handle_update(update):
    """Traite une mise à jour Telegram ; renvoie le TelegramChannel relié, ou None."""
    from events.models import Event, TelegramChannel
    from events.services.realtime import broadcast
    from events.ui_i18n import user_ui_lang

    # Le bot a été retiré d'un groupe : on désactive ce groupe.
    member = update.get("my_chat_member")
    if member:
        status = (member.get("new_chat_member") or {}).get("status")
        if status in ("left", "kicked"):
            for ch in TelegramChannel.objects.filter(chat_id=str(member["chat"]["id"]), active=True):
                ch.active = False
                ch.save(update_fields=["active"])
                broadcast(ch.event, "telegram", {})
        return None

    msg = update.get("message") or update.get("channel_post") or update.get("edited_message") or update.get("edited_channel_post")
    if not msg:
        return None
    chat = msg.get("chat") or {}
    # Un groupe devenu « supergroupe » change d'identifiant.
    if msg.get("migrate_to_chat_id"):
        TelegramChannel.objects.filter(chat_id=str(chat.get("id"))).update(chat_id=str(msg["migrate_to_chat_id"]))
        return None
    if chat.get("type") == "private":
        return _handle_private(msg)
    text = msg.get("text") or msg.get("caption") or ""
    m = TOKEN_RE.search(text)
    if not m or chat.get("type") == "private":
        return None
    event = Event.objects.filter(telegram_token=m.group(0)).first()
    if not event:
        return None
    ch, _ = TelegramChannel.objects.update_or_create(
        event=event, chat_id=str(chat["id"]),
        defaults={"title": chat.get("title") or chat.get("username") or "Telegram", "kind": chat.get("type", ""), "active": True})
    lang = user_ui_lang(event.owner)
    where = WHERE.get(lang, WHERE["fr"])[1 if chat.get("type") == "channel" else 0]
    api("sendMessage", chat_id=chat["id"], text=LINKED.get(lang, LINKED["fr"]).format(where=where, title=event.title_in(lang if lang in event.languages else event.languages[0])))
    api("deleteMessage", chat_id=chat["id"], message_id=msg.get("message_id"))  # le jeton ne reste pas visible (si le bot en a le droit)
    broadcast(event, "telegram", {"title": ch.title})
    return ch


REACH_KEY = "miel-telegram-reachable"


def probe(force=False):
    """Le serveur peut-il joindre Telegram ? True / False, ou None si aucun bot n'est configuré.

    Sur l'offre gratuite de PythonAnywhere, api.telegram.org est bloqué : la liaison ne peut pas se faire.
    Le résultat est gardé 10 minutes pour ne pas ralentir les pages."""
    from django.core.cache import cache
    if not cfg("TELEGRAM_BOT_TOKEN"):
        return None
    v = None if force else cache.get(REACH_KEY)
    if v is None:
        try:
            r = requests.get(f"https://api.telegram.org/bot{cfg('TELEGRAM_BOT_TOKEN')}/getMe", timeout=6)
            v = bool(r.ok)
        except requests.RequestException as exc:
            log.warning("Telegram injoignable : %s", redact(exc))
            v = False
        cache.set(REACH_KEY, v, 600)
    return v


def check_now():
    """Bouton « Vérifier » : relève tout de suite les messages reçus par le bot (sans attendre le planificateur)."""
    from events.models import ScheduledJob
    if not probe(force=True):
        return False
    row = ScheduledJob.objects.filter(name="telegram_poll").first()
    offset = (row.state or {}).get("offset") if row else None
    new = poll_once(offset)
    if row and new and new != offset:
        ScheduledJob.objects.filter(name="telegram_poll").update(state={"offset": new})
    return True


def poll_once(offset=None, timeout=0):
    """Relève les mises à jour (si aucun webhook n'est configuré). Renvoie le prochain offset."""
    data = {"timeout": timeout, "allowed_updates": '["message","channel_post","edited_message","edited_channel_post","my_chat_member"]'}
    if offset:
        data["offset"] = offset
    res = api("getUpdates", **data) or {}
    for upd in res.get("result", []):
        try:
            handle_update(upd)
        except Exception as exc:  # pragma: no cover
            log.exception("Mise à jour Telegram ignorée : %s", exc)
        offset = upd["update_id"] + 1
    return offset
