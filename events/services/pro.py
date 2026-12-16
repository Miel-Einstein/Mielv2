"""Miel Pro et Miel Academy : prix, quota d'événements actifs, progression, certificat.

Prix validés :
- Pro 5 : 19 €/mois pour les partenaires certifiés Miel Academy, 39 € sinon. Pro 12 : 39 € / 69 €.
- Paiement à l'année : 2 mois offerts (on paie 10 mois).
- Quota : événements actifs en même temps (un événement passé depuis plus d'un jour libère sa place).
- Miel Academy, vendue à part : 79 €, ou 39 € pour les inscriptions jusqu'au 25 mars 2027 inclus.
Pas encore de paiement en ligne : demandes « en attente », activées par un admin (ou tout de suite si MIEL_DEMO_PAYMENTS).
"""
import secrets
from datetime import date, timedelta

from django.utils import timezone

from events.academy_content import MODULES, PASS_SCORE, BY_KEY
from events.services.offers import demo_payments

PRO_PLANS = {
    "pro5": {"name": "Pro 5", "quota": 5, "certified": 1900, "standard": 3900},
    "pro12": {"name": "Pro 12", "quota": 12, "certified": 3900, "standard": 6900},
}
ACADEMY_PRICE, ACADEMY_EARLY_PRICE, ACADEMY_EARLY_UNTIL = 7900, 3900, date(2027, 3, 25)
CERT_YEARS = 2


# ------------------------------------------------------------------ Pro
def account(user):
    from events.models import ProAccount
    return ProAccount.objects.filter(user=user).first() if user and user.is_authenticated else None


def is_active(acc, today=None):
    return bool(acc and acc.status == "active" and acc.active_until and acc.active_until >= (today or timezone.localdate()))


def is_pro(user):
    return is_active(account(user))


def certificate(user):
    from events.models import Certificate
    today = timezone.localdate()
    return Certificate.objects.filter(user=user, expires_at__gte=today).first() if user and user.is_authenticated else None


def pro_price(user, plan, billing):
    """Prix d'une période : mensuel, ou annuel = 10 mois. Prix partenaire si le certificat est valable."""
    certified = certificate(user) is not None
    month = PRO_PLANS[plan]["certified" if certified else "standard"]
    return (month * 10 if billing == "year" else month), certified


def active_events(user, today=None):
    today = today or timezone.localdate()
    from django.db.models import Q
    return user.events.filter(offer="pro").filter(Q(date__isnull=True) | Q(date__gte=today - timedelta(days=1)))


def quota(acc):
    return PRO_PLANS[acc.plan]["quota"] if acc else 0


def room_left(user):
    acc = account(user)
    if not is_active(acc):
        return 0
    return max(0, quota(acc) - active_events(user).count())


def request_pro(user, plan, billing, company=""):
    from events.models import ProAccount
    if plan not in PRO_PLANS or billing not in ("month", "year"):
        raise ValueError("Formule inconnue")
    price, certified = pro_price(user, plan, billing)
    acc, _ = ProAccount.objects.get_or_create(user=user)
    if is_active(acc) and acc.plan == plan and acc.billing == billing:
        raise ValueError("Cette formule est déjà active")
    acc.plan, acc.billing, acc.price_cents, acc.certified_price = plan, billing, price, certified
    if company:
        acc.company = company[:120]
    if not is_active(acc):
        acc.status = "pending"
    acc.save()
    if demo_payments():
        activate(acc)
    return acc


def activate(acc):
    """Paiement reçu : active (ou prolonge) le compte Pro pour un mois ou un an."""
    start = max(timezone.localdate(), acc.active_until or timezone.localdate())
    acc.active_until = start + (timedelta(days=365) if acc.billing == "year" else timedelta(days=31))
    acc.status = "active"
    acc.save()
    from events.models import Notification
    lang = user_ui_lang(acc.user)
    Notification.objects.create(user=acc.user, title=_msg("pro_s", lang, plan=PRO_PLANS[acc.plan]["name"]),
                                text=_msg("pro_b", lang, date=f"{acc.active_until:%d/%m/%Y}"), url="/app/pro/")
    return acc


def attach(user, event):
    """Fait passer un événement du pro sur son compte Pro (s'il reste de la place)."""
    if event.owner_id != user.id:
        raise ValueError("Cet événement n'est pas à toi")
    if event.offer == "pro":
        return event
    if room_left(user) <= 0:
        raise ValueError("Quota atteint : un événement passé libère sa place, ou passe à Pro 12")
    event.offer = "pro"
    event.save(update_fields=["offer"])
    return event


def client_link(event):
    if not event.client_token:
        event.client_token = secrets.token_urlsafe(18)
        event.save(update_fields=["client_token"])
    return event.client_token


def brand(event):
    """Logo et nom du pro sur les pages invités, si l'événement est sur un compte Pro actif."""
    if event.offer != "pro":
        return None
    acc = account(event.owner)
    if not is_active(acc) or not (acc.logo or acc.company):
        return None
    return {"company": acc.company, "logo": acc.logo.url if acc.logo else ""}


# ------------------------------------------------------------------ Academy
def academy_price(today=None):
    return ACADEMY_EARLY_PRICE if (today or timezone.localdate()) <= ACADEMY_EARLY_UNTIL else ACADEMY_PRICE


def enrollment(user):
    from events.models import AcademyEnrollment
    return AcademyEnrollment.objects.filter(user=user).first() if user and user.is_authenticated else None


def has_access(user):
    e = enrollment(user)
    return bool(e and e.status == "paid") or bool(user and user.is_superuser)


def enroll(user):
    from events.models import AcademyEnrollment
    e, created = AcademyEnrollment.objects.get_or_create(user=user, defaults={"price_cents": academy_price()})
    if demo_payments() and e.status != "paid":
        mark_enrollment_paid(e)
    return e


def mark_enrollment_paid(e):
    e.status, e.paid_at = "paid", timezone.now()
    e.save(update_fields=["status", "paid_at"])
    from events.models import Notification
    lang = user_ui_lang(e.user)
    Notification.objects.create(user=e.user, title=_msg("academy_s", lang), text=_msg("academy_b", lang, n=len(MODULES)), url="/academie/")
    return e


def progress(user):
    from events.models import ModuleProgress
    rows = {p.module: p for p in ModuleProgress.objects.filter(user=user)}
    out = []
    for m in MODULES:
        p = rows.get(m["key"])
        out.append({"module": m, "read": bool(p and p.read_at), "exercise": bool(p and p.exercise_at),
                    "score": p.best_score if p else 0, "attempts": p.attempts if p else 0, "passed": bool(p and p.passed_at)})
    return out


def mark(user, key, what):
    from events.models import ModuleProgress
    p, _ = ModuleProgress.objects.get_or_create(user=user, module=key)
    setattr(p, "read_at" if what == "read" else "exercise_at", timezone.now())
    p.save()
    return p


def grade(user, key, answers):
    """Corrige le quiz d'un module. Réussi à 80 %. Renvoie (score, réussi, détail par question)."""
    from events.models import ModuleProgress
    quiz = BY_KEY[key]["quiz"]
    detail = [str(answers.get(f"q{i}")) == str(q["ok"]) for i, q in enumerate(quiz)]
    score = round(100 * sum(detail) / len(quiz))
    p, _ = ModuleProgress.objects.get_or_create(user=user, module=key)
    p.attempts += 1
    p.best_score = max(p.best_score, score)
    passed = score >= PASS_SCORE
    if passed and not p.passed_at:
        p.passed_at = timezone.now()
    p.save()
    if passed:
        issue_certificate(user)
    return score, passed, detail


def all_passed(user):
    from events.models import ModuleProgress
    return ModuleProgress.objects.filter(user=user, passed_at__isnull=False, module__in=[m["key"] for m in MODULES]).count() == len(MODULES)


def issue_certificate(user, name=""):
    """Tous les modules réussis : certificat valable 2 ans (un nouveau si l'ancien a expiré)."""
    from events.models import Certificate, Notification
    if not all_passed(user):
        return None
    cert = certificate(user)
    if cert:
        return cert
    today = timezone.localdate()
    number = f"MIEL-{today:%Y}-{secrets.token_hex(3).upper()}"
    cert = Certificate.objects.create(user=user, number=number, name=(name or user.get_full_name() or user.username)[:120],
                                      issued_at=today, expires_at=today.replace(year=today.year + CERT_YEARS) if not (today.month == 2 and today.day == 29) else today + timedelta(days=730))
    lang = user_ui_lang(user)
    Notification.objects.create(user=user, title=_msg("cert_s", lang),
                                text=_msg("cert_b", lang, number=number, date=f"{cert.expires_at:%d/%m/%Y}"), url="/academie/")
    return cert


# ------------------------------------------------------------------ notifications, dans la langue du compte
_MSG = {
    "pro_s": {"fr": "💼 Miel Pro actif : {plan}", "en": "💼 Miel Pro active: {plan}", "it": "💼 Miel Pro attivo: {plan}", "ln": "💼 Miel Pro ezali kosala : {plan}",
              "zh": "💼 Miel Pro 已开通：{plan}", "sw": "💼 Miel Pro iko hai: {plan}", "ja": "💼 Miel Pro 有効：{plan}"},
    "pro_b": {"fr": "Ton compte Pro est actif jusqu'au {date}.", "en": "Your Pro account is active until {date}.", "it": "Il tuo account Pro è attivo fino al {date}.",
              "ln": "Compte Pro na yo ezali kosala tii {date}.", "zh": "你的 Pro 账户有效期至 {date}。", "sw": "Akaunti yako ya Pro iko hai hadi {date}.",
              "ja": "Pro アカウントの有効期限は {date} です。"},
    "academy_s": {"fr": "🎓 Bienvenue dans Miel Academy", "en": "🎓 Welcome to Miel Academy", "it": "🎓 Benvenuto in Miel Academy", "ln": "🎓 Boyei malamu na Miel Academy",
                  "zh": "🎓 欢迎来到 Miel 学院", "sw": "🎓 Karibu Miel Academy", "ja": "🎓 Miel アカデミーへようこそ"},
    "academy_b": {"fr": "Les {n} modules sont ouverts. Bonne formation !", "en": "The {n} modules are open. Enjoy the course!", "it": "I {n} moduli sono aperti. Buona formazione!",
                  "ln": "Ba module {n} efungwami. Formation malamu !", "zh": "全部 {n} 个模块已开放。祝学习顺利！", "sw": "Moduli {n} zimefunguliwa. Mafunzo mema!",
                  "ja": "全 {n} モジュールが開きました。学習を楽しんでください！"},
    "cert_s": {"fr": "🎓 Tu es Partenaire Miel certifié !", "en": "🎓 You are a Certified Miel Partner!", "it": "🎓 Sei Partner Miel certificato!",
               "ln": "🎓 Ozali Partenaire Miel certifié !", "zh": "🎓 你已成为 Miel 认证合作伙伴！", "sw": "🎓 Wewe ni Mshirika wa Miel Aliyethibitishwa!",
               "ja": "🎓 Miel 認定パートナーになりました！"},
    "cert_b": {"fr": "Certificat {number}, valable jusqu'au {date}. Les prix Pro partenaires s'appliquent maintenant.",
               "en": "Certificate {number}, valid until {date}. Partner Pro prices now apply.",
               "it": "Certificato {number}, valido fino al {date}. Ora si applicano i prezzi Pro partner.",
               "ln": "Certificat {number}, ezali na nguya tii {date}. Ntalo Pro ya partenaire ebandi kosala.",
               "zh": "证书 {number}，有效期至 {date}。现在可享受合作伙伴 Pro 价格。",
               "sw": "Cheti {number}, halali hadi {date}. Bei za Pro kwa washirika zinatumika sasa.",
               "ja": "認定証 {number}（有効期限 {date}）。パートナー向け Pro 料金が適用されます。"},
}

# Espagnol et portugais du Brésil (v1.21.0)
for _k, (_es, _pt) in {
    "pro_s": ("💼 Miel Pro activo: {plan}", "💼 Miel Pro ativo: {plan}"),
    "pro_b": ("Tu cuenta Pro está activa hasta el {date}.", "Sua conta Pro está ativa até {date}."),
    "academy_s": ("🎓 Bienvenido/a a Miel Academy", "🎓 Boas-vindas à Miel Academy"),
    "academy_b": ("Los {n} módulos están abiertos. ¡Buena formación!", "Os {n} módulos estão abertos. Bom curso!"),
    "cert_s": ("🎓 ¡Eres Socio Miel certificado!", "🎓 Você é Parceiro Miel certificado!"),
    "cert_b": ("Certificado {number}, válido hasta el {date}. Ahora se aplican los precios Pro de socio.",
               "Certificado {number}, válido até {date}. Os preços Pro de parceiro já valem."),
}.items():
    _MSG[_k].update(es=_es, pt=_pt)


def _msg(key, lang, **kw):
    t = _MSG[key]
    return (t.get(lang) or t["fr"]).format(**kw)


def user_ui_lang(user):
    from events.ui_i18n import user_ui_lang as f
    return f(user)

