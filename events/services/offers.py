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
    "placement_auto": "Placement automatique des tables",
    "delegues": "Délégués de l'Alerter (rôles avec leurs propres rappels)",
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
# Mariage Prestige retiré de la vente (v1.18.0) : ses promesses (domaine personnalisé, cérémonies liées, aide prioritaire)
# n'existent pas encore. La ligne reste dans PLANS pour les événements qui l'auraient déjà.
BUYABLE = ["fete", "grande_fete", "mariage_essentiel", "mariage_complet", "entreprise"]
# Forfaits proposés en premier selon le type d'événement
SUGGESTED = {"mariage": ["mariage_essentiel", "mariage_complet"], "entreprise": ["entreprise"]}
# Forfaits qu'un événement peut acheter, selon son type (v1.19.0) : un mariage ne prend que les forfaits Mariage,
# une entreprise le forfait Entreprise, les autres fêtes Fête ou Grande fête. Le type ne change plus après un achat.
PLANS_BY_TYPE = {"mariage": ["mariage_essentiel", "mariage_complet"], "entreprise": ["entreprise"]}
OTHER_PLANS = ["fete", "grande_fete"]


def plans_for(event):
    return PLANS_BY_TYPE.get(event.type, OTHER_PLANS)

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
        if plan not in BUYABLE or plan not in plans_for(event):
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
    order = plans_for(event)
    plans = []
    for k in order:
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
    lang = owner_lang(ev)
    label = _label(purchase.label, lang)
    text = msg("paid", lang, label=label)
    if not kind.startswith("plan:"):
        text += "\n\n" + pitch(ev, lang=lang)
    notify_owner(ev, f"✅ {label}", text, url=f"/app/e/{ev.slug}/?flash=offre")
    return purchase


# ------------------------------------------------------------------ avertissements
# Messages envoyés à l'organisateur (e-mail, Telegram, cloche), dans la langue de son compte.
# Le lingala est une première version, à faire relire.
MSG = {
    "paid": {"fr": "« {label} » est actif sur ton événement. Merci de faire confiance à Miel !",
             "en": "“{label}” is active on your event. Thank you for trusting Miel!",
             "it": "«{label}» è attivo sul tuo evento. Grazie per la fiducia in Miel!",
             "ln": "« {label} » ezali kosala na fɛti na yo. Matondi mpo na confiance na Miel !",
             "zh": "“{label}”已在你的活动上生效。感谢信任 Miel！",
             "sw": "«{label}» imewashwa kwenye tukio lako. Asante kwa kuiamini Miel!",
             "ja": "「{label}」があなたのイベントで有効になりました。Miel をご利用いただきありがとうございます！"},
    "head_trial": {"fr": "Choisis ton forfait pendant l'essai : -{d} %. ", "en": "Choose your plan during the trial: -{d} %. ",
                   "it": "Scegli il tuo pacchetto durante la prova: -{d} %. ", "ln": "Pona forfait na yo na tango ya essai : -{d} %. ",
                   "zh": "试用期间选择方案：优惠 {d} %。", "sw": "Chagua mpango wako wakati wa majaribio: -{d} %. ",
                   "ja": "お試し期間中にプランを選ぶと -{d} %。"},
    "head_keep": {"fr": "Garde tout en choisissant ton forfait : ", "en": "Keep everything by choosing your plan: ",
                  "it": "Mantieni tutto scegliendo il tuo pacchetto: ", "ln": "Bomba nyonso na kopona forfait na yo : ",
                  "zh": "选择方案即可保留全部内容：", "sw": "Hifadhi kila kitu kwa kuchagua mpango wako: ", "ja": "プランを選べばすべてそのまま使えます："},
    "instead": {"fr": " (au lieu de {p})", "en": " (instead of {p})", "it": " (invece di {p})", "ln": " (na esika ya {p})",
                "zh": "（原价 {p}）", "sw": " (badala ya {p})", "ja": "（通常 {p}）"},
    "once": {"fr": ". Payé une seule fois, sans abonnement.", "en": ". Paid only once, no subscription.",
             "it": ". Pagato una sola volta, senza abbonamento.", "ln": ". Efutami mbala moko, abonnement te.",
             "zh": "。一次性付费，无需订阅。", "sw": ". Hulipwa mara moja tu, bila usajili wa kudumu.", "ja": "。一回払い、サブスクリプションなし。"},
    "blocked_s": {"fr": "⚠️ Un invité n'a pas pu répondre", "en": "⚠️ A guest couldn't respond", "it": "⚠️ Un invitato non ha potuto rispondere",
                  "ln": "⚠️ Moyangami moko akokaki koyanola te", "zh": "⚠️ 有一位宾客无法回复", "sw": "⚠️ Mgeni mmoja hakuweza kujibu", "ja": "⚠️ ゲストが回答できませんでした"},
    "blocked_b": {"fr": "Ton événement est complet ({used}/{limit} personnes) : la dernière réponse a été bloquée. Ajoute 10 invitations (2,99 €) ou choisis un forfait pour accueillir tout le monde.",
                  "en": "Your event is full ({used}/{limit} people): the last response was blocked. Add 10 invitations (€2.99) or choose a plan to welcome everyone.",
                  "it": "Il tuo evento è al completo ({used}/{limit} persone): l'ultima risposta è stata bloccata. Aggiungi 10 inviti (2,99 €) o scegli un pacchetto per accogliere tutti.",
                  "ln": "Fɛti na yo etondi ({used}/{limit} bato) : eyano ya nsuka ekangami. Bakisa ba libyangi 10 (2,99 €) to pona forfait mpo na koyamba bato nyonso.",
                  "zh": "你的活动已满（{used}/{limit} 人）：最后一条回复被拦截。增加 10 份邀请（2.99 €）或选择方案，即可接待所有人。",
                  "sw": "Tukio lako limejaa (watu {used}/{limit}): jibu la mwisho limezuiwa. Ongeza mialiko 10 (2,99 €) au chagua mpango ili kuwakaribisha wote.",
                  "ja": "イベントが満員です（{used}/{limit} 人）。最後の回答はブロックされました。招待を 10 件追加（2.99 €）するか、プランを選んで全員を迎えましょう。"},
    "full_s": {"fr": "⚠️ Ton événement est complet", "en": "⚠️ Your event is full", "it": "⚠️ Il tuo evento è al completo", "ln": "⚠️ Fɛti na yo etondi",
               "zh": "⚠️ 你的活动已满", "sw": "⚠️ Tukio lako limejaa", "ja": "⚠️ イベントが満員です"},
    "full_b": {"fr": "{used}/{limit} personnes : la prochaine réponse sera bloquée.", "en": "{used}/{limit} people: the next response will be blocked.",
               "it": "{used}/{limit} persone: la prossima risposta sarà bloccata.", "ln": "{used}/{limit} bato : eyano oyo ekoya ekokangama.",
               "zh": "{used}/{limit} 人：下一条回复将被拦截。", "sw": "Watu {used}/{limit}: jibu linalofuata litazuiwa.", "ja": "{used}/{limit} 人：次の回答はブロックされます。"},
    "near_s": {"fr": "⚠️ Presque complet", "en": "⚠️ Almost full", "it": "⚠️ Quasi al completo", "ln": "⚠️ Ekómi pene ya kotonda",
               "zh": "⚠️ 即将满员", "sw": "⚠️ Karibu kujaa", "ja": "⚠️ まもなく満員"},
    "near_b": {"fr": "{used}/{limit} personnes : il reste {left} place(s).", "en": "{used}/{limit} people: {left} place(s) left.",
               "it": "{used}/{limit} persone: resta/restano {left} posto/i.", "ln": "{used}/{limit} bato : esika {left} etikali.",
               "zh": "{used}/{limit} 人：还剩 {left} 个名额。", "sw": "Watu {used}/{limit}: zimebaki nafasi {left}.", "ja": "{used}/{limit} 人：残り {left} 枠です。"},
    "end_s": {"fr": "⚠️ Ton essai est terminé", "en": "⚠️ Your trial is over", "it": "⚠️ La tua prova è terminata", "ln": "⚠️ Essai na yo esili",
              "zh": "⚠️ 你的试用已结束", "sw": "⚠️ Majaribio yako yamekwisha", "ja": "⚠️ お試し期間が終了しました"},
    "end_b": {"fr": "Ton événement est maintenant en lecture seule : tout est gardé, rien n'est supprimé. Prolonge l'essai de 5 jours (1,99 €) ou choisis un forfait pour continuer.",
              "en": "Your event is now read-only: everything is kept, nothing is deleted. Extend the trial by 5 days (€1.99) or choose a plan to continue.",
              "it": "Il tuo evento è ora in sola lettura: tutto è conservato, niente viene cancellato. Prolunga la prova di 5 giorni (1,99 €) o scegli un pacchetto per continuare.",
              "ln": "Fɛti na yo ekoki kaka kotángama sikoyo : nyonso ebombami, eloko moko elongolami te. Bakisa essai na mikolo 5 (1,99 €) to pona forfait mpo na kokoba.",
              "zh": "你的活动现已变为只读：所有内容均保留，不会删除。将试用延长 5 天（1.99 €）或选择方案即可继续。",
              "sw": "Tukio lako sasa ni la kusoma tu: kila kitu kimehifadhiwa, hakuna kinachofutwa. Ongeza majaribio kwa siku 5 (1,99 €) au chagua mpango ili kuendelea.",
              "ja": "イベントは閲覧専用になりました。すべて保存され、何も削除されません。お試しを 5 日間延長（1.99 €）するか、プランを選んで続けましょう。"},
    "j0_s": {"fr": "⚠️ Dernier jour d'essai", "en": "⚠️ Last day of your trial", "it": "⚠️ Ultimo giorno di prova", "ln": "⚠️ Mokolo ya nsuka ya essai",
             "zh": "⚠️ 试用最后一天", "sw": "⚠️ Siku ya mwisho ya majaribio", "ja": "⚠️ お試し最終日"},
    "j0_b": {"fr": "Ton essai se termine dans moins de 24 heures. Après, l'événement passera en lecture seule (rien n'est supprimé).",
             "en": "Your trial ends in less than 24 hours. After that, the event becomes read-only (nothing is deleted).",
             "it": "La tua prova termina tra meno di 24 ore. Dopo, l'evento passerà in sola lettura (niente viene cancellato).",
             "ln": "Essai na yo ekosila na se ya ngonga 24. Sima, fɛti ekokoma ya kotánga kaka (eloko moko elongolami te).",
             "zh": "你的试用将在 24 小时内结束。之后活动将变为只读（不会删除任何内容）。",
             "sw": "Majaribio yako yanaisha chini ya saa 24. Baadaye, tukio litakuwa la kusoma tu (hakuna kinachofutwa).",
             "ja": "お試し期間は 24 時間以内に終了します。その後、イベントは閲覧専用になります（何も削除されません）。"},
    "j2_s": {"fr": "⚠️ Plus que 2 jours d'essai", "en": "⚠️ Only 2 days of trial left", "it": "⚠️ Solo 2 giorni di prova", "ln": "⚠️ Etikali mikolo 2 ya essai",
             "zh": "⚠️ 试用仅剩 2 天", "sw": "⚠️ Zimebaki siku 2 za majaribio", "ja": "⚠️ お試し残り 2 日"},
    "j2_b": {"fr": "Ton essai se termine dans 2 jours.", "en": "Your trial ends in 2 days.", "it": "La tua prova termina tra 2 giorni.",
             "ln": "Essai na yo ekosila na mikolo 2.", "zh": "你的试用将在 2 天后结束。", "sw": "Majaribio yako yanaisha baada ya siku 2.", "ja": "お試し期間はあと 2 日で終了します。"},
}


# Espagnol et portugais du Brésil (v1.21.0)
_ES_PT = {
    "paid": ("«{label}» está activo en tu evento. ¡Gracias por confiar en Miel!", "“{label}” está ativo no seu evento. Obrigado por confiar no Miel!"),
    "head_trial": ("Elige tu plan durante la prueba: -{d} %. ", "Escolha seu plano durante o teste: -{d} %. "),
    "head_keep": ("Consérvalo todo eligiendo tu plan: ", "Mantenha tudo escolhendo seu plano: "),
    "instead": (" (en lugar de {p})", " (em vez de {p})"),
    "once": (". Un solo pago, sin suscripción.", ". Pago uma única vez, sem assinatura."),
    "blocked_s": ("⚠️ Un invitado no ha podido responder", "⚠️ Um convidado não conseguiu responder"),
    "blocked_b": ("Tu evento está completo ({used}/{limit} personas): la última respuesta se ha bloqueado. Añade 10 invitaciones (2,99 €) o elige un plan para acoger a todos.",
                  "Seu evento está lotado ({used}/{limit} pessoas): a última resposta foi bloqueada. Adicione 10 convites (2,99 €) ou escolha um plano para receber todo mundo."),
    "full_s": ("⚠️ Tu evento está completo", "⚠️ Seu evento está lotado"),
    "full_b": ("{used}/{limit} personas: la próxima respuesta se bloqueará.", "{used}/{limit} pessoas: a próxima resposta será bloqueada."),
    "near_s": ("⚠️ Casi completo", "⚠️ Quase lotado"),
    "near_b": ("{used}/{limit} personas: queda(n) {left} plaza(s).", "{used}/{limit} pessoas: resta(m) {left} vaga(s)."),
    "end_s": ("⚠️ Tu prueba ha terminado", "⚠️ Seu teste terminou"),
    "end_b": ("Tu evento ahora es de solo lectura: todo se conserva, no se borra nada. Amplía la prueba 5 días (1,99 €) o elige un plan para continuar.",
              "Seu evento agora está somente leitura: tudo é mantido, nada é apagado. Prolongue o teste por 5 dias (1,99 €) ou escolha um plano para continuar."),
    "j0_s": ("⚠️ Último día de prueba", "⚠️ Último dia de teste"),
    "j0_b": ("Tu prueba termina en menos de 24 horas. Después, el evento pasará a solo lectura (no se borra nada).",
             "Seu teste termina em menos de 24 horas. Depois, o evento passará a somente leitura (nada é apagado)."),
    "j2_s": ("⚠️ Solo quedan 2 días de prueba", "⚠️ Só restam 2 dias de teste"),
    "j2_b": ("Tu prueba termina dentro de 2 días.", "Seu teste termina em 2 dias."),
}
for _k, (_es, _pt) in _ES_PT.items():
    MSG[_k].update(es=_es, pt=_pt)

def msg(key, lang, **kw):
    t = MSG[key]
    return (t.get(lang) or t["fr"]).format(**kw)


def owner_lang(event):
    from events.ui_i18n import user_ui_lang
    return user_ui_lang(event.owner)


def _label(text, lang):
    """Nom d'un forfait ou d'un petit plus dans la langue de l'organisateur (catalogue de l'interface)."""
    from events.ui_i18n import ui
    return ui(text, lang)


def pitch(event, now=None, lang="fr"):
    """L'offre présentée à chaque avertissement et à chaque renouvellement."""
    names = plans_for(event)
    parts = []
    for k in names:
        price, disc = plan_price(event, k, now)
        parts.append(f"{_label(PLANS[k]['name'], lang)} {euros(price)}" + (msg("instead", lang, p=euros(PLANS[k]['price'])) if disc else ""))
    head = msg("head_trial", lang, d=TRIAL_DISCOUNT) if trial_active(event, now) else msg("head_keep", lang)
    return head + " · ".join(parts) + msg("once", lang)


def _warn(event, key, what, **kw):
    if key in (event.offer_log or []):
        return False
    from events.services.notify import notify_owner
    event.offer_log = (event.offer_log or [])[-40:] + [key]
    event.save(update_fields=["offer_log"])
    lang = owner_lang(event)
    notify_owner(event, msg(what + "_s", lang), msg(what + "_b", lang, **kw) + "\n\n" + pitch(event, lang=lang), url=f"/app/e/{event.slug}/?flash=offre")
    return True


def check_people(event, blocked=False):
    """Après une réponse (ou une réponse refusée) : avertit l'organisateur quand c'est presque plein ou plein."""
    limit = people_limit(event)
    if limit is None:
        return False
    used = people_used(event)
    if blocked:
        return _warn(event, f"blocked-{limit}-{timezone.now():%Y%m%d}", "blocked", used=used, limit=limit)
    if used >= limit:
        return _warn(event, f"full-{limit}", "full", used=used, limit=limit)
    if used >= limit - max(1, limit // 10):
        return _warn(event, f"near-{limit}", "near", used=used, limit=limit, left=limit - used)
    return False


def check_time(event, now=None):
    """Essai : 2 jours avant la fin, le dernier jour, puis à la fin (lecture seule)."""
    if not is_trial(event) or not event.trial_ends_at:
        return False
    now = now or timezone.now()
    stamp = f"{event.trial_ends_at:%Y%m%d%H%M}"
    left = event.trial_ends_at - now
    if left <= timedelta(0):
        return _warn(event, f"end-{stamp}", "end")
    if left <= timedelta(days=1):
        return _warn(event, f"j0-{stamp}", "j0")
    if left <= timedelta(days=2):
        return _warn(event, f"j2-{stamp}", "j2")
    return False
