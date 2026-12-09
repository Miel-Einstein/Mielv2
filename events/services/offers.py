"""Offres Miel : essai gratuit, forfaits payés une fois par événement, petits plus.

Règles (validées avec le fondateur) :
- Essai : 5 jours, 5 invités maximum (personnes qui viennent : invité + accompagnants + enfants), sans carte bancaire.
- Pendant l'essai, choisir un forfait coûte 20 % de moins. Les fonctions premium sont visibles mais verrouillées.
- Fin de l'essai : l'événement passe en lecture seule. Rien n'est supprimé.
- Avertissements ⚠️ (cloche, bulle de l'assistant, e-mail, Telegram) : presque plein, plein (le suivant est bloqué),
  2 jours avant la fin, dernier jour, essai terminé. Chaque avertissement présente aussi l'offre.
- Petits plus : +10 invitations, prolonger l'essai de 5 jours, modèle de carte premium, fichiers prêts à imprimer.
- Pas encore de paiement en ligne : un achat reste « en attente » jusqu'à ce qu'un admin le marque payé,
  sauf si MIEL_DEMO_PAYMENTS est activé (démonstration : appliqué tout de suite).
"""
from datetime import timedelta

from django.conf import settings
from django.utils import timezone

TRIAL_DAYS = 5
TRIAL_PEOPLE = 5
TRIAL_DISCOUNT = 20  # %

# Fonctions premium contrôlées par l'offre
FEATURES = {
    "ecran": "Écran géant",
    "direct": "Direct vidéo",
    "carte_premium": "Modèle de carte premium (Luxe doré)",
    "print": "Fichiers prêts à imprimer (plan de table en PDF / affiche)",
}
PREMIUM_TEMPLATES = {"luxe"}
ALL = set(FEATURES)

# price en centimes ; people = None : sans limite
PLANS = {
    "essai": {"name": "Essai gratuit", "price": 0, "people": TRIAL_PEOPLE, "features": set()},
    "fete": {"name": "Fête", "price": 690, "people": 60, "features": {"print", "direct"}},
    "grande_fete": {"name": "Grande fête", "price": 1490, "people": 200, "features": ALL},
    "mariage_essentiel": {"name": "Mariage Essentiel", "price": 4900, "people": 150, "features": {"print", "direct", "carte_premium"}},
    "mariage_complet": {"name": "Mariage Complet", "price": 11900, "people": None, "features": ALL},
    "mariage_prestige": {"name": "Mariage Prestige", "price": 21900, "people": None, "features": ALL},
    "entreprise": {"name": "Entreprise", "price": 4900, "people": 200, "features": ALL},
    "beta": {"name": "Bêta", "price": 0, "people": None, "features": ALL},
    "pro": {"name": "Miel Pro", "price": 0, "people": None, "features": ALL},
}
BUYABLE = ["fete", "grande_fete", "mariage_essentiel", "mariage_complet", "mariage_prestige", "entreprise"]
# Forfaits proposés en premier selon le type d'événement
SUGGESTED = {"mariage": ["mariage_essentiel", "mariage_complet", "mariage_prestige"], "entreprise": ["entreprise", "grande_fete"]}

EXTRAS = {
    "plus10": {"name": "+10 invitations", "price": 299},
    "extend": {"name": "Prolonger l'essai de 5 jours", "price": 199},
    "carte_premium": {"name": "Modèle de carte premium", "price": 199},
    "print": {"name": "Fichiers prêts à imprimer", "price": 299},
}


def euros(cents):
    return f"{cents / 100:.2f}".replace(".", ",") + " €"


# ------------------------------------------------------------------ état
def is_trial(event):
    return event.offer == "essai"


def trial_active(event, now=None):
    return is_trial(event) and bool(event.trial_ends_at) and (now or timezone.now()) < event.trial_ends_at


def read_only(event, now=None):
    """Essai terminé sans forfait (ou compte Pro arrêté) : on peut tout regarder, plus rien modifier."""
    if event.offer == "pro":
        from events.services import pro
        return not pro.is_pro(event.owner)
    return is_trial(event) and not trial_active(event, now)


def people_limit(event):
    base = PLANS.get(event.offer, PLANS["essai"])["people"]
    return None if base is None else base + (event.extra_guests or 0)


def people_used(event):
    """Personnes qui viennent : invités qui ont dit oui, leurs accompagnants et leurs enfants."""
    from events.models import Child, Companion
    att = event.guests.filter(attending=True)
    return att.count() + Companion.objects.filter(guest__in=att).count() + Child.objects.filter(guest__in=att).count()


def allows(event, feature):
    return feature in PLANS.get(event.offer, PLANS["essai"])["features"] or feature in (event.extras or [])


def plan_price(event, plan, now=None):
    """Prix d'un forfait pour cet événement : -20 % pendant l'essai, différence seulement si on monte de forfait."""
    base = PLANS[plan]["price"]
    if trial_active(event, now):
        return round(base * (100 - TRIAL_DISCOUNT) / 100), TRIAL_DISCOUNT
    if event.offer in BUYABLE:
        return max(0, base - PLANS[event.offer]["price"]), 0
    return base, 0


def can_buy(event, kind):
    if kind.startswith("plan:"):
        plan = kind[5:]
        if plan not in BUYABLE:
            return False
        if event.offer in BUYABLE and PLANS[plan]["price"] <= PLANS[event.offer]["price"]:
            return False  # on ne redescend pas
        return event.offer not in ("beta", "pro")
    if kind.startswith("extra:"):
        x = kind[6:]
        if x not in EXTRAS:
            return False
        if x == "extend":
            return is_trial(event)
        if x in ("carte_premium", "print"):
            return not allows(event, x)
        return people_limit(event) is not None
    return False


def status(event, now=None):
    """Tout ce que l'interface doit savoir pour afficher l'offre de cet événement."""
    now = now or timezone.now()
    limit, used = people_limit(event), people_used(event)
    left = None
    if is_trial(event) and event.trial_ends_at:
        left = max(0, int((event.trial_ends_at - now).total_seconds()))
    order = SUGGESTED.get(event.type, ["fete", "grande_fete"])
    plans = []
    for k in order + [k for k in BUYABLE if k not in order]:
        price, disc = plan_price(event, k, now)
        plans.append({"key": k, "name": PLANS[k]["name"], "base": PLANS[k]["price"], "price": price, "discount": disc,
                      "people": PLANS[k]["people"], "suggested": k in order, "can_buy": can_buy(event, "plan:" + k),
                      "features": sorted(PLANS[k]["features"])})
    pending = list(event.purchases.filter(status="pending").values("id", "label", "amount_cents", "created_at"))
    return {
        "offer": event.offer, "name": PLANS.get(event.offer, PLANS["essai"])["name"],
        "trial": is_trial(event), "trial_active": trial_active(event, now), "read_only": read_only(event, now),
        "trial_ends_at": event.trial_ends_at.isoformat() if event.trial_ends_at else None, "seconds_left": left,
        "people_limit": limit, "people_used": used, "discount": TRIAL_DISCOUNT if trial_active(event, now) else 0,
        "features": {f: {"label": FEATURES[f], "on": allows(event, f)} for f in FEATURES},
        "plans": plans,
        "extras": [{"key": k, "name": v["name"], "price": v["price"], "can_buy": can_buy(event, "extra:" + k)} for k, v in EXTRAS.items()],
        "pending": [{**p, "created_at": p["created_at"].isoformat()} for p in pending],
        "demo_payments": demo_payments(),
    }


# ------------------------------------------------------------------ achats
def demo_payments():
    return bool(getattr(settings, "MIEL_DEMO_PAYMENTS", settings.DEBUG))


def create_purchase(event, user, kind):
    from events.models import Purchase
    if not can_buy(event, kind):
        raise ValueError("Cet achat n'est pas possible pour cet événement")
    if kind.startswith("plan:"):
        plan = kind[5:]
        price, disc = plan_price(event, plan)
        label = "Forfait " + PLANS[plan]["name"] + (f" (-{disc} % pendant l'essai)" if disc else "")
    else:
        x = kind[6:]
        price, disc, label = EXTRAS[x]["price"], 0, EXTRAS[x]["name"]
    p = Purchase.objects.create(event=event, user=user, kind=kind, label=label, amount_cents=price, discount=disc)
    if demo_payments() or price == 0:
        mark_paid(p)
    return p


def mark_paid(purchase):
    """Applique l'achat à l'événement (appelé par l'admin « Marquer payé » ou en mode démonstration)."""
    if purchase.status == "paid":
        return purchase
    ev = purchase.event
    kind = purchase.kind
    if kind.startswith("plan:"):
        ev.offer = kind[5:]
    elif kind == "extra:plus10":
        ev.extra_guests = (ev.extra_guests or 0) + 10
    elif kind == "extra:extend":
        start = max(timezone.now(), ev.trial_ends_at or timezone.now())
        ev.trial_ends_at = start + timedelta(days=TRIAL_DAYS)
    elif kind in ("extra:carte_premium", "extra:print"):
        ev.extras = sorted(set(ev.extras or []) | {kind[6:]})
    ev.save()
    purchase.status, purchase.paid_at = "paid", timezone.now()
    purchase.save(update_fields=["status", "paid_at"])
    from events.services.notify import notify_owner
    text = f"« {purchase.label} » est actif sur ton événement. Merci de faire confiance à Miel !"
    if not kind.startswith("plan:"):
        text += "\n\n" + pitch(ev)
    notify_owner(ev, f"✅ {purchase.label}", text, url=f"/app/e/{ev.slug}/?flash=offre")
    return purchase


# ------------------------------------------------------------------ avertissements
def pitch(event, now=None):
    """L'offre présentée à chaque avertissement et à chaque renouvellement."""
    names = SUGGESTED.get(event.type, ["fete", "grande_fete"])
    parts = []
    for k in names:
        price, disc = plan_price(event, k, now)
        parts.append(f"{PLANS[k]['name']} {euros(price)}" + (f" (au lieu de {euros(PLANS[k]['price'])})" if disc else ""))
    head = f"Choisis ton forfait pendant l'essai : -{TRIAL_DISCOUNT} %. " if trial_active(event, now) else "Garde tout en choisissant ton forfait : "
    return head + " · ".join(parts) + ". Payé une seule fois, sans abonnement."


def _warn(event, key, subject, text):
    if key in (event.offer_log or []):
        return False
    from events.services.notify import notify_owner
    event.offer_log = (event.offer_log or [])[-40:] + [key]
    event.save(update_fields=["offer_log"])
    notify_owner(event, subject, text + "\n\n" + pitch(event), url=f"/app/e/{event.slug}/?flash=offre")
    return True


def check_people(event, blocked=False):
    """Après une réponse (ou une réponse refusée) : avertit l'organisateur quand c'est presque plein ou plein."""
    limit = people_limit(event)
    if limit is None:
        return False
    used = people_used(event)
    if blocked:
        return _warn(event, f"blocked-{limit}-{timezone.now():%Y%m%d}", "⚠️ Un invité n'a pas pu répondre",
                     f"Ton événement est complet ({used}/{limit} personnes) : la dernière réponse a été bloquée. "
                     "Ajoute 10 invitations (2,99 €) ou choisis un forfait pour accueillir tout le monde.")
    if used >= limit:
        return _warn(event, f"full-{limit}", "⚠️ Ton événement est complet",
                     f"{used}/{limit} personnes : la prochaine réponse sera bloquée.")
    if used >= limit - max(1, limit // 10):
        return _warn(event, f"near-{limit}", "⚠️ Presque complet",
                     f"{used}/{limit} personnes : il reste {limit - used} place(s).")
    return False


def check_time(event, now=None):
    """Essai : 2 jours avant la fin, le dernier jour, puis à la fin (lecture seule)."""
    if not is_trial(event) or not event.trial_ends_at:
        return False
    now = now or timezone.now()
    stamp = f"{event.trial_ends_at:%Y%m%d%H%M}"
    left = event.trial_ends_at - now
    if left <= timedelta(0):
        return _warn(event, f"end-{stamp}", "⚠️ Ton essai est terminé",
                     "Ton événement est maintenant en lecture seule : tout est gardé, rien n'est supprimé. "
                     "Prolonge l'essai de 5 jours (1,99 €) ou choisis un forfait pour continuer.")
    if left <= timedelta(days=1):
        return _warn(event, f"j0-{stamp}", "⚠️ Dernier jour d'essai",
                     "Ton essai se termine dans moins de 24 heures. Après, l'événement passera en lecture seule (rien n'est supprimé).")
    if left <= timedelta(days=2):
        return _warn(event, f"j2-{stamp}", "⚠️ Plus que 2 jours d'essai",
                     "Ton essai se termine dans 2 jours.")
    return False
