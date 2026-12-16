"""Logique de l'Alerter : rappels de tâches, budget, invités, médias des moments."""
from datetime import datetime, time, timedelta
from decimal import Decimal

from django.db import IntegrityError
from django.utils import timezone

from events.models import AlertLog, t
from events.services import notify
from events.services.defaults import BUDGET_THRESHOLDS, GUEST_MILESTONES
from events.services.seating import persons
from events.ui_i18n import user_ui_lang

REMIND_DAYS = {7, 1, 0}  # rappels à J-7, J-1 et le jour même de l'échéance

# Messages envoyés, dans la langue de chaque destinataire (organisateur : langue de son compte ; délégué : sa langue).
# Le lingala est une première version, à faire relire.
MSG = {
    "task_subject": {"fr": "⏰ Rappel : {title}", "en": "⏰ Reminder: {title}", "it": "⏰ Promemoria: {title}", "ln": "⏰ Bokundoli : {title}"},
    "task_body": {
        "fr": "Bonjour 👋\n{role}\nTâche : {title} — avant le {due}\nÉvénement : {event}\nPour toute question, contactez l'organisateur : {email}",
        "en": "Hello 👋\n{role}\nTask: {title} — before {due}\nEvent: {event}\nAny questions? Contact the organiser: {email}",
        "it": "Ciao 👋\n{role}\nCompito: {title} — entro il {due}\nEvento: {event}\nPer qualsiasi domanda, contatta l'organizzatore: {email}",
        "ln": "Mbote 👋\n{role}\nMosala : {title} — liboso ya {due}\nFɛti : {event}\nSoki ozali na motuna, benga mobongisi : {email}"},
    "role": {"fr": "Rôle : {name}", "en": "Role: {name}", "it": "Ruolo: {name}", "ln": "Mosala na yo : {name}"},
    "budget_subject": {"fr": "💰 Budget à {pct}%", "en": "💰 Budget at {pct}%", "it": "💰 Budget al {pct}%", "ln": "💰 Mbongo esalelami {pct}%"},
    "budget_body": {"fr": "Vous avez utilisé {used} {cur} sur {budget} {cur}.", "en": "You have used {used} {cur} out of {budget} {cur}.",
                    "it": "Hai usato {used} {cur} su {budget} {cur}.", "ln": "Bosaleli {used} {cur} na kati ya {budget} {cur}."},
    "guests_subject": {"fr": "👥 Réponses en retard", "en": "👥 Late replies", "it": "👥 Risposte in ritardo", "ln": "👥 Biyano ezali kozanga"},
    "guests_body": {
        "fr": "À J{off}, {conf} personnes confirmées sur {need} attendues ({pct}%). Pensez à relancer les invités sans réponse.",
        "en": "At D{off}, {conf} people confirmed out of {need} expected ({pct}%). Remember to remind the guests who haven't replied.",
        "it": "A G{off}, {conf} persone confermate su {need} attese ({pct}%). Ricordati di sollecitare gli invitati che non hanno risposto.",
        "ln": "Na J{off}, bato {conf} bandimi na kati ya {need} oyo tozelaki ({pct}%). Bokundola babyangami oyo bazongisi naino te."},
    "photo_subject": {"fr": "📷 Photo manquante", "en": "📷 Missing photo", "it": "📷 Foto mancante", "ln": "📷 Elili ezangi"},
    "photo_body": {"fr": "La photo du moment « {m} » n'est pas encore chargée.", "en": "The photo for the moment “{m}” hasn't been uploaded yet.",
                   "it": "La foto del momento «{m}» non è ancora stata caricata.", "ln": "Elili ya ntango « {m} » etíami naino te."},
    "sched_body": {"fr": "Le moment « {m} » commence dans moins de {left} et sa photo manque.", "en": "The moment “{m}” starts in less than {left} and its photo is missing.",
                   "it": "Il momento «{m}» inizia tra meno di {left} e manca la foto.", "ln": "Ntango « {m} » ekobanda na {left} mpe elili na yango ezali te."},
    "kids_subject": {"fr": "👶 Table des enfants", "en": "👶 Children's table", "it": "👶 Tavolo dei bambini", "ln": "👶 Mesa ya bana"},
    "kids_body": {"fr": "Personne n'est encore désigné pour surveiller la table des enfants.", "en": "Nobody has been chosen yet to look after the children's table.",
                  "it": "Nessuno è ancora stato scelto per sorvegliare il tavolo dei bambini.", "ln": "Moto moko te aponami naino mpo na kokengela mesa ya bana."},
}


# Chinois, swahili, japonais
_NEW = {
    "task_subject": {"zh": "⏰ 提醒：{title}", "sw": "⏰ Kikumbusho: {title}", "ja": "⏰ リマインダー：{title}"},
    "task_body": {"zh": "你好 👋\n{role}\n任务：{title} — 截止 {due}\n活动：{event}\n如有疑问，请联系策划者：{email}",
                  "sw": "Habari 👋\n{role}\nKazi: {title} — kabla ya {due}\nTukio: {event}\nUna swali? Wasiliana na mratibu: {email}",
                  "ja": "こんにちは 👋\n{role}\nタスク：{title} — 期限 {due}\nイベント：{event}\nご不明な点は主催者へ：{email}"},
    "role": {"zh": "角色：{name}", "sw": "Jukumu: {name}", "ja": "役割：{name}"},
    "budget_subject": {"zh": "💰 预算已用 {pct}%", "sw": "💰 Bajeti imefika {pct}%", "ja": "💰 予算 {pct}%"},
    "budget_body": {"zh": "你已使用 {used} {cur}，预算为 {budget} {cur}。", "sw": "Umetumia {used} {cur} kati ya {budget} {cur}.",
                    "ja": "{budget} {cur} のうち {used} {cur} を使用しました。"},
    "guests_subject": {"zh": "👥 回复延迟", "sw": "👥 Majibu yamechelewa", "ja": "👥 回答の遅れ"},
    "guests_body": {"zh": "距活动 {off} 天时，{need} 位预期宾客中已确认 {conf} 位（{pct}%）。别忘了提醒尚未回复的宾客。",
                    "sw": "Siku {off} kabla, watu {conf} wamethibitisha kati ya {need} wanaotarajiwa ({pct}%). Kumbuka kuwakumbusha wageni ambao hawajajibu.",
                    "ja": "{off}日前の時点で、予定 {need} 人中 {conf} 人が出席確定（{pct}%）です。未回答のゲストへのリマインドをお忘れなく。"},
    "photo_subject": {"zh": "📷 缺少照片", "sw": "📷 Picha haipo", "ja": "📷 写真がありません"},
    "photo_body": {"zh": "精彩时刻「{m}」的照片尚未上传。", "sw": "Picha ya tukio «{m}» bado haijapakiwa.", "ja": "ハイライト「{m}」の写真がまだアップロードされていません。"},
    "sched_body": {"zh": "精彩时刻「{m}」将在 {left} 内开始，但缺少照片。", "sw": "Tukio «{m}» linaanza baada ya chini ya {left} na picha yake haipo.",
                   "ja": "ハイライト「{m}」が {left} 以内に始まりますが、写真がありません。"},
    "kids_subject": {"zh": "👶 儿童桌", "sw": "👶 Meza ya watoto", "ja": "👶 キッズテーブル"},
    "kids_body": {"zh": "还没有人被指定看护儿童桌。", "sw": "Bado hakuna aliyechaguliwa kuangalia meza ya watoto.", "ja": "キッズテーブルの見守り役がまだ決まっていません。"},
}
for _k, _v in _NEW.items():
    MSG[_k].update(_v)

# Espagnol et portugais du Brésil (v1.21.0)
_ES_PT = {
    "task_subject": {"es": "⏰ Recordatorio: {title}", "pt": "⏰ Lembrete: {title}"},
    "task_body": {"es": "Hola 👋\n{role}\nTarea: {title} — antes del {due}\nEvento: {event}\n¿Alguna pregunta? Contacta con el organizador: {email}",
                  "pt": "Olá 👋\n{role}\nTarefa: {title} — até {due}\nEvento: {event}\nDúvidas? Fale com o organizador: {email}"},
    "role": {"es": "Rol: {name}", "pt": "Função: {name}"},
    "budget_subject": {"es": "💰 Presupuesto al {pct}%", "pt": "💰 Orçamento em {pct}%"},
    "budget_body": {"es": "Has usado {used} {cur} de {budget} {cur}.", "pt": "Você usou {used} {cur} de {budget} {cur}."},
    "guests_subject": {"es": "👥 Respuestas con retraso", "pt": "👥 Respostas atrasadas"},
    "guests_body": {"es": "A {off} días, {conf} personas confirmadas de {need} esperadas ({pct}%). Recuerda escribir a los invitados que no han respondido.",
                    "pt": "A {off} dias, {conf} pessoas confirmadas de {need} esperadas ({pct}%). Lembre de cobrar os convidados que não responderam."},
    "photo_subject": {"es": "📷 Falta una foto", "pt": "📷 Foto faltando"},
    "photo_body": {"es": "La foto del momento «{m}» aún no está cargada.", "pt": "A foto do momento “{m}” ainda não foi carregada."},
    "sched_body": {"es": "El momento «{m}» empieza en menos de {left} y le falta la foto.", "pt": "O momento “{m}” começa em menos de {left} e está sem foto."},
    "kids_subject": {"es": "👶 Mesa de los niños", "pt": "👶 Mesa das crianças"},
    "kids_body": {"es": "Todavía no se ha designado a nadie para vigilar la mesa de los niños.", "pt": "Ainda ninguém foi escolhido para cuidar da mesa das crianças."},
}
for _k, _v in _ES_PT.items():
    MSG[_k].update(_v)


def msg(key, lang, **kw):
    table = MSG[key]
    return table.get(lang, table["fr"]).format(**kw)


def budget_status(event):
    used = sum((i.price or Decimal(0)) for i in event.alerter_items.filter(active=True))
    pct = int(used / event.budget * 100) if event.budget else 0
    return {"used": float(used), "budget": float(event.budget), "pct": pct, "over": float(max(Decimal(0), used - event.budget))}


def guest_status(event, today=None):
    today = today or timezone.localdate()
    confirmed = len(persons(event))
    target = event.guest_target or 0
    rows = []
    for offset, pct in GUEST_MILESTONES:
        need = round(target * pct / 100)
        day = event.due_date(offset)
        rows.append({"offset": offset, "pct": pct, "need": need, "day": day.isoformat() if day else None,
                     "reached": confirmed >= need, "passed": bool(day and today >= day)})
    return {"confirmed": confirmed, "target": target, "milestones": rows}


def warnings(event):
    """Alertes affichées en permanence dans le panneau (sans envoi)."""
    out = []
    for m in event.moments.all():
        if m.needs_photo and m.status == "ready":
            out.append(f"Photo du moment « {t(m.title, 'fr')} » pas encore chargée")
    if event.kids_invited and event.kids_table and not event.supervisor_name:
        out.append("Trouver quelqu'un pour surveiller la table des enfants")
    b = budget_status(event)
    if b["pct"] > 100:
        out.append(f"Budget dépassé de {b['over']:.0f} {event.currency}")
    return out


def _log_once(event, key, message):
    try:
        _, created = AlertLog.objects.get_or_create(event=event, key=key, defaults={"message": message})
        return created
    except IntegrityError:  # deux tâches Celery en même temps
        return False


def _recipients(event, item=None):
    if item and item.role and item.role.active:
        return list(item.role.contacts.all())
    return []


def _send(event, build, item=None):
    """build(lang) -> (sujet, texte) : chaque destinataire reçoit le message dans sa langue."""
    for c in _recipients(event, item):
        notify.notify_contact(c, *build(c.language or "fr"))
    notify.notify_owner(event, *build(user_ui_lang(event.owner)))


def _ev_title(event, lang):
    return event.title_in(lang if lang in (event.languages or []) else (event.languages or ["fr"])[0])


def task_message(event, item, lang="fr"):
    item.event = event
    dt = item.due_datetime()
    due = f"{timezone.localtime(dt):%d/%m/%Y %H:%M}" if dt else ""
    role = msg("role", lang, name=item.role.name) if item.role else ""
    return msg("task_body", lang, role=role, title=item.title, due=due, event=_ev_title(event, lang), email=event.owner.email)


REMINDER_GRACE = timedelta(hours=36)  # un rappel manqué (site sans visite) part encore dans les 36 h


def run_for_event(event, today=None, now=None):
    """Envoie les alertes dues. Les rappels de tâches partent aux moments choisis (par défaut 1 semaine, 1 jour et
    à l'heure de l'échéance) ; chaque rappel ne part qu'une fois, et repart si la date de la tâche change."""
    if now is None:
        now = timezone.make_aware(datetime.combine(today, time(9, 30))) if today else timezone.now()
    today = today or timezone.localdate(now)
    if not event.has("alerter"):
        return 0
    sent = 0
    # 1) Tâches (avec ou sans date d'événement : une date choisie à la main suffit)
    for item in event.alerter_items.filter(active=True, done=False, kind="task").select_related("role"):
        if item.role and not item.role.active:
            continue
        item.event = event
        due_dt = item.due_datetime()
        if not due_dt:
            continue
        for minutes in item.reminder_list():
            fire = due_dt - timedelta(minutes=minutes)
            if not (fire <= now < fire + REMINDER_GRACE):
                continue
            if _log_once(event, f"task-{item.id}-{minutes}-{due_dt:%Y%m%d%H%M}", item.title):
                left = (timezone.localtime(due_dt).date() - today).days
                _send(event, lambda l, item=item, left=left: (msg("task_subject", l, title=item.title), task_message(event, item, l)), item)
                sent += 1
    if not event.date:
        return sent
    # 2) Budget
    b = budget_status(event)
    for th in BUDGET_THRESHOLDS:
        if b["pct"] >= th and _log_once(event, f"budget-{th}", f"Budget à {b['pct']}%"):
            _send(event, lambda l: (msg("budget_subject", l, pct=b["pct"]), msg("budget_body", l, used=f"{b['used']:.0f}", budget=f"{b['budget']:.0f}", cur=event.currency)))
            sent += 1
    # 3) Nombre d'invités aux paliers
    g = guest_status(event, today)
    for row in g["milestones"]:
        if row["passed"] and not row["reached"] and _log_once(event, f"guests-{row['offset']}", "palier invités"):
            _send(event, lambda l, row=row: (msg("guests_subject", l), msg("guests_body", l, off=row["offset"], conf=g["confirmed"], need=row["need"], pct=row["pct"])))
            sent += 1
    # 4) Médias des moments forts (J-7, J-1, jour J)
    left_event = (event.date - today).days
    if left_event in REMIND_DAYS:
        for m in event.moments.filter(kind="reveal", status="ready"):
            if m.needs_photo and _log_once(event, f"moment-{m.id}-{left_event}", "photo manquante"):
                _send(event, lambda l, m=m: (msg("photo_subject", l), msg("photo_body", l, m=t(m.title, l))))
                sent += 1
    # 5) Surveillance de la table des enfants
    if event.kids_table and not event.supervisor_name and left_event in REMIND_DAYS and _log_once(event, f"supervisor-{left_event}", "surveillant"):
        _send(event, lambda l: (msg("kids_subject", l), msg("kids_body", l)))
        sent += 1
    return sent


def check_scheduled_moments(event, now=None):
    """1 h et 10 min avant un moment à heure fixe : vérifie la photo."""
    now = now or timezone.now()
    sent = 0
    for m in event.moments.filter(status="ready", scheduled_at__isnull=False):
        delta = m.scheduled_at - now
        for label, win in (("1h", timedelta(hours=1)), ("10min", timedelta(minutes=10))):
            if timedelta(0) < delta <= win and m.needs_photo and _log_once(event, f"sched-{m.id}-{label}", "photo"):
                _send(event, lambda l, m=m, label=label: (msg("photo_subject", l), msg("sched_body", l, m=t(m.title, l), left=label)))
                sent += 1
        if delta <= timedelta(0) and m.status == "ready":
            from events.views_api import launch_moment_obj

            launch_moment_obj(m, as_message=m.needs_photo)
    return sent
