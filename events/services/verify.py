"""Validation de l'adresse e-mail à l'inscription.

- Le compte est créé inactif ; un e-mail (dans la langue choisie à l'inscription) contient un lien d'activation.
- Le lien ne sert qu'une fois et expire après 24 h. Un nouvel e-mail annule le précédent.
- Renvoi limité : 1 par minute, 5 par jour. Les comptes jamais activés sont supprimés après 7 jours.
- Si aucun serveur d'e-mail n'est réglé (ni page Configuration, ni .env), la validation est sautée : sinon personne ne pourrait s'inscrire.
"""
import hashlib
import logging
import secrets
from datetime import timedelta

from django.contrib.auth.models import User
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone

from events.config import cfg
from events.models import EmailVerification

log = logging.getLogger(__name__)
VALID_HOURS = 24
PER_MINUTE, PER_DAY = 1, 5
UNVERIFIED_DAYS = 7

TEXTS = {
    "fr": {"subject": "Active ton compte Miel 🐝", "hello": "Bonjour {name} 🐝",
           "intro": "Bienvenue sur Miel ! Pour activer ton compte, confirme ton adresse e-mail :",
           "button": "Activer mon compte", "valid": "Ce lien ne fonctionne qu'une fois et expire dans 24 heures.",
           "ignore": "Si tu n'as pas créé de compte sur Miel, ignore simplement cet e-mail.", "sign": "L'équipe Miel"},
    "en": {"subject": "Activate your Miel account 🐝", "hello": "Hello {name} 🐝",
           "intro": "Welcome to Miel! To activate your account, please confirm your e-mail address:",
           "button": "Activate my account", "valid": "This link works only once and expires in 24 hours.",
           "ignore": "If you didn't create a Miel account, just ignore this e-mail.", "sign": "The Miel team"},
    "it": {"subject": "Attiva il tuo account Miel 🐝", "hello": "Ciao {name} 🐝",
           "intro": "Benvenuto/a su Miel! Per attivare il tuo account, conferma il tuo indirizzo e-mail:",
           "button": "Attiva il mio account", "valid": "Questo link funziona una sola volta e scade tra 24 ore.",
           "ignore": "Se non hai creato un account su Miel, ignora questa e-mail.", "sign": "Il team Miel"},
    "ln": {"subject": "Fungola compte na yo ya Miel 🐝", "hello": "Mbote {name} 🐝",
           "intro": "Boyei malamu na Miel ! Mpo na kofungola compte na yo, ndimisa adresse e-mail na yo :",
           "button": "Fungola compte na ngai", "valid": "Lien oyo esalaka mbala moko kaka mpe ekosila na ngonga 24.",
           "ignore": "Soki ozali ye te osalaki compte na Miel, tika e-mail oyo.", "sign": "Équipe Miel"},
    "zh": {"subject": "激活你的 Miel 账户 🐝", "hello": "{name}，你好 🐝",
           "intro": "欢迎来到 Miel！请确认你的邮箱地址以激活账户：",
           "button": "激活我的账户", "valid": "该链接只能使用一次，24 小时后失效。",
           "ignore": "如果你没有在 Miel 上创建账户，请忽略此邮件。", "sign": "Miel 团队"},
    "sw": {"subject": "Washa akaunti yako ya Miel 🐝", "hello": "Habari {name} 🐝",
           "intro": "Karibu Miel! Ili kuwasha akaunti yako, tafadhali thibitisha anwani yako ya barua pepe:",
           "button": "Washa akaunti yangu", "valid": "Kiungo hiki kinafanya kazi mara moja tu na kinaisha baada ya saa 24.",
           "ignore": "Kama hukufungua akaunti ya Miel, puuza barua pepe hii.", "sign": "Timu ya Miel"},
    "ja": {"subject": "Miel アカウントを有効にしてください 🐝", "hello": "{name} さん、こんにちは 🐝",
           "intro": "Miel へようこそ！アカウントを有効にするため、メールアドレスを確認してください：",
           "button": "アカウントを有効にする", "valid": "このリンクは1回のみ有効で、24時間で期限切れになります。",
           "ignore": "Miel でアカウントを作成していない場合は、このメールを無視してください。", "sign": "Miel チーム"},
    "es": {"subject": "Activa tu cuenta de Miel 🐝", "hello": "Hola, {name} 🐝",
           "intro": "¡Bienvenido/a a Miel! Para activar tu cuenta, confirma tu dirección de correo:",
           "button": "Activar mi cuenta", "valid": "Este enlace solo funciona una vez y caduca en 24 horas.",
           "ignore": "Si no has creado una cuenta en Miel, ignora este correo.", "sign": "El equipo de Miel"},
    "pt": {"subject": "Ative sua conta Miel 🐝", "hello": "Olá, {name} 🐝",
           "intro": "Boas-vindas ao Miel! Para ativar sua conta, confirme seu endereço de e-mail:",
           "button": "Ativar minha conta", "valid": "Este link funciona uma única vez e expira em 24 horas.",
           "ignore": "Se você não criou uma conta no Miel, ignore este e-mail.", "sign": "Equipe Miel"},
}


def required():
    """La validation n'est demandée que si un vrai serveur d'e-mail est réglé."""
    return bool(cfg("EMAIL_HOST"))


def _hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


def can_send(user):
    now = timezone.now()
    qs = EmailVerification.objects.filter(user=user)
    if qs.filter(created_at__gte=now - timedelta(minutes=1)).count() >= PER_MINUTE:
        return False, "minute"
    if qs.filter(created_at__gte=now - timedelta(days=1)).count() >= PER_DAY:
        return False, "day"
    return True, ""


def send(user, lang, request=None):
    lang = lang if lang in TEXTS else "fr"
    EmailVerification.objects.filter(user=user, used_at__isnull=True).update(replaced=True)
    token = secrets.token_urlsafe(32)
    EmailVerification.objects.create(user=user, token_hash=_hash(token), lang=lang,
                                     expires_at=timezone.now() + timedelta(hours=VALID_HOURS))
    path = reverse("activate", kwargs={"token": token})
    link = request.build_absolute_uri(path) if request else cfg("SITE_URL") + path
    t = TEXTS[lang]
    ctx = {"t": t, "hello": t["hello"].format(name=user.get_username()), "link": link, "lang": lang}
    text = "\n\n".join([ctx["hello"], t["intro"], link, t["valid"], t["ignore"], t["sign"]])
    msg = EmailMultiAlternatives(t["subject"], text, to=[user.email])
    msg.attach_alternative(render_to_string("registration/activation_email.html", ctx), "text/html")
    msg.send()
    return link


def check(token):
    """Renvoie (état, user) : ok, used, expired, replaced, invalid."""
    v = EmailVerification.objects.select_related("user").filter(token_hash=_hash(token or "")).first()
    if not v:
        return "invalid", None
    if v.used_at or v.user.is_active:
        return "used", v.user
    if v.replaced:
        return "replaced", v.user
    if v.expires_at < timezone.now():
        return "expired", v.user
    return "ok", v.user


def activate(token):
    state, user = check(token)
    if state != "ok":
        return state, user
    now = timezone.now()
    EmailVerification.objects.filter(token_hash=_hash(token)).update(used_at=now)
    EmailVerification.objects.filter(user=user, used_at__isnull=True).update(replaced=True)
    user.is_active = True
    user.save(update_fields=["is_active"])
    return "ok", user


def purge_unverified():
    """Comptes jamais activés après 7 jours : supprimés (le nom d'utilisateur redevient libre)."""
    limit = timezone.now() - timedelta(days=UNVERIFIED_DAYS)
    qs = User.objects.filter(is_active=False, date_joined__lt=limit, email_verifications__isnull=False, last_login__isnull=True).distinct()
    n = qs.count()
    for u in qs:
        u.delete()
    return n
