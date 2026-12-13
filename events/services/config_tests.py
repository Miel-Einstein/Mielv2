"""Boutons « Tester » de la page Configuration : chaque test renvoie (ok, message) en français simple."""
import requests
from django.core.mail import EmailMessage

from events.config import cfg
from events.redact import redact

TIMEOUT = 15
BLOCKED = ("Connexion impossible. Sur un compte gratuit PythonAnywhere, ce site n'est sans doute pas autorisé "
           "(liste des sites autorisés) : il faut un compte payant.")


def _net_error(exc):
    text = redact(exc)
    if "ProxyError" in text or "Tunnel connection failed" in text or "403" in text:
        return BLOCKED
    return "Connexion impossible : " + text[:200]


def test_telegram(request):
    token = cfg("TELEGRAM_BOT_TOKEN")
    if not token:
        return False, "Aucun token Telegram : remplis « Token du bot » puis enregistre."
    try:
        me = requests.get(f"https://api.telegram.org/bot{token}/getMe", timeout=TIMEOUT).json()
    except requests.RequestException as exc:
        return False, "Telegram : " + _net_error(exc)
    if not me.get("ok"):
        return False, "Telegram refuse ce token (révoqué ou mal copié). Demande-en un nouveau à @BotFather."
    name = me["result"].get("username", "")
    msg = f"✅ Telegram : bot @{name} joignable."
    if cfg("TELEGRAM_BOT_USERNAME") and cfg("TELEGRAM_BOT_USERNAME").lower() != name.lower():
        msg += f" ⚠️ Le nom du bot réglé ne correspond pas : mets « {name} »."
    site, secret = cfg("SITE_URL"), cfg("TELEGRAM_WEBHOOK_SECRET")
    if site.startswith("https://") and secret:
        hook = f"{site}/telegram/webhook/{secret}/"
        try:
            r = requests.post(f"https://api.telegram.org/bot{token}/setWebhook", timeout=TIMEOUT, data={
                "url": hook, "secret_token": secret,
                "allowed_updates": '["message","channel_post","edited_message","edited_channel_post","my_chat_member"]'}).json()
            msg += " Webhook branché sur ton site." if r.get("ok") else f" ⚠️ Webhook non branché : {r.get('description', '?')}"
        except requests.RequestException as exc:
            msg += " ⚠️ Webhook : " + _net_error(exc)
    else:
        msg += " (Webhook non branché : il faut l'adresse du site en https.)"
    return True, msg


def test_email(request):
    to = request.user.email or cfg("EMAIL_HOST_USER")
    if not to:
        return False, "Ton compte admin n'a pas d'adresse e-mail : ajoute-la dans Utilisateurs, ou remplis « Identifiant »."
    from django.conf import settings
    via_brevo = bool((getattr(settings, "BREVO_API_KEY", "") or "").strip())
    if not via_brevo and not cfg("EMAIL_HOST"):
        return False, "Aucun serveur SMTP réglé : les e-mails s'affichent seulement dans la console. Remplis « Serveur SMTP » (Gmail : smtp.gmail.com)."
    try:
        EmailMessage("🐝 Test Miel", "Si tu lis ce message, l'envoi d'e-mails de Miel fonctionne.", to=[to]).send()
    except Exception as exc:
        text = str(exc)
        if "Username and Password not accepted" in text or "535" in text:
            return False, "Gmail refuse la connexion : utilise un mot de passe d'application (16 lettres), pas ton mot de passe Gmail."
        if "Network is unreachable" in text or "Connection refused" in text or "111" in text:
            return False, "Serveur SMTP injoignable. Sur un compte gratuit PythonAnywhere, seul smtp.gmail.com est autorisé."
        if via_brevo:
            return False, "Brevo refuse l'envoi : vérifie BREVO_API_KEY et que l'expéditeur (DEFAULT_FROM_EMAIL) est validé dans Brevo. " + redact(text)[:160]
        return False, "E-mail non envoyé : " + redact(text)[:200]
    return True, f"✅ E-mail de test envoyé à {to}{' (Brevo)' if via_brevo else ''}. Regarde ta boîte (et les spams)."


def test_ai(request):
    key = cfg("AI_API_KEY")
    if not key:
        return False, "Aucune clé API : remplis « Clé API Anthropic » puis enregistre."
    try:
        r = requests.post("https://api.anthropic.com/v1/messages", timeout=TIMEOUT, headers={
            "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
            json={"model": cfg("AI_MODEL") or "claude-haiku-5-5", "max_tokens": 30,
                  "messages": [{"role": "user", "content": "Réponds seulement : OK"}]})
    except requests.RequestException as exc:
        return False, "IA : " + _net_error(exc)
    if r.status_code == 401:
        return False, "La clé API est refusée (révoquée ou mal copiée)."
    if r.status_code == 404:
        return False, f"Modèle inconnu : « {cfg('AI_MODEL')} ». Vérifie le nom du modèle."
    if not r.ok:
        return False, f"L'API a répondu {r.status_code} : {r.text[:160]}"
    state = "activé" if cfg("AI_ENABLED") else "désactivé (coche « Assistant IA activé » pour l'utiliser)"
    return True, f"✅ L'IA répond (modèle {cfg('AI_MODEL')}). Assistant {state}."


def test_giphy(request):
    key = cfg("GIPHY_API_KEY")
    if not key:
        return False, "Aucune clé GIPHY : crée-en une gratuitement sur developers.giphy.com, puis colle-la ici."
    try:
        r = requests.get("https://api.giphy.com/v1/gifs/trending", params={"api_key": key, "limit": 1, "rating": "g"}, timeout=TIMEOUT)
    except requests.RequestException:
        # Le serveur n'en a pas besoin : la recherche se fait depuis le téléphone des invités
        return True, ("ℹ️ Le serveur ne peut pas joindre GIPHY (normal sur un compte gratuit PythonAnywhere). "
                      "Ce n'est pas grave : la recherche de GIF se fait depuis le téléphone des invités.")
    if r.status_code in (401, 403):
        return False, "GIPHY refuse cette clé."
    return (True, "✅ Clé GIPHY valide.") if r.ok else (False, f"GIPHY a répondu {r.status_code}.")


TESTS = {"telegram": test_telegram, "email": test_email, "ai": test_ai, "giphy": test_giphy}


def run(what, request):
    fn = TESTS.get(what)
    return fn(request) if fn else (False, "Test inconnu.")
