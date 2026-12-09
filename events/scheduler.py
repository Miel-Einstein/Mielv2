"""Planificateur intégré à Miel : les tâches de fond sont déclarées ici, dans Django.

Pourquoi pas APScheduler ou Celery beat ? Ils tournent dans des « threads » à l'intérieur du site, et
PythonAnywhere désactive les threads dans les applications web. Ce planificateur n'en a pas besoin :

1. Chaque tâche est déclarée avec @job (toutes les N minutes, ou chaque jour à une heure donnée).
2. Son état (dernier passage, résultat, prochain passage) est gardé dans la base : modèle ScheduledJob,
   visible dans l'admin (« Tâches planifiées ») avec un bouton « Lancer maintenant ».
3. Qui déclenche ?
   - Par défaut, les visites du site : juste après avoir envoyé la page au visiteur (signal request_finished),
     Miel regarde au plus une fois par minute s'il y a une tâche à faire. Le visiteur n'attend jamais.
   - Sur un hébergement qui permet un processus permanent : `python manage.py run_scheduler`.
   - À la main, si besoin : `python manage.py run_tasks`.
   Une tâche n'est jamais lancée deux fois en même temps : elle est « réservée » dans la base avant de tourner.
"""
import logging
import time as _time
from dataclasses import dataclass
from datetime import datetime, time, timedelta
from typing import Callable, Optional

from django.conf import settings
from django.core.cache import cache
from django.db.models import F, Q
from django.utils import timezone

from events.redact import redact

log = logging.getLogger(__name__)
LOCK_TIMEOUT = timedelta(minutes=15)  # une tâche « en cours » depuis plus longtemps est considérée comme plantée
TICK_EVERY = 60  # secondes entre deux vérifications déclenchées par les visites


@dataclass
class Job:
    name: str
    label: str
    func: Callable
    every: Optional[timedelta] = None
    at: Optional[time] = None  # heure locale (TIME_ZONE)

    def schedule_text(self):
        if self.at is not None:
            return f"Chaque jour à {self.at:%H:%M}"
        mins = int(self.every.total_seconds() // 60)
        if mins % 60 == 0:
            h = mins // 60
            return "Toutes les heures" if h == 1 else f"Toutes les {h} heures"
        return "Toutes les minutes" if mins == 1 else f"Toutes les {mins} minutes"

    def next_after(self, now):
        if self.at is not None:
            local = timezone.localtime(now)
            cand = local.replace(hour=self.at.hour, minute=self.at.minute, second=0, microsecond=0)
            if cand <= local:
                cand += timedelta(days=1)
            return cand
        return now + self.every


JOBS: dict = {}


def job(name, label, every=None, at=None):
    """Déclare une tâche planifiée. La fonction renvoie un petit texte de résultat (ou un nombre)."""
    assert (every is None) != (at is None), "every OU at"

    def deco(func):
        JOBS[name] = Job(name=name, label=label, func=func, every=every, at=at)
        return func

    return deco


def _model():
    from events.models import ScheduledJob
    return ScheduledJob


def sync():
    """Crée les lignes des tâches déclarées (au premier passage, la tâche est due tout de suite… sauf les quotidiennes)."""
    ScheduledJob = _model()
    now = timezone.now()
    existing = set(ScheduledJob.objects.values_list("name", flat=True))
    for j in JOBS.values():
        if j.name not in existing:
            ScheduledJob.objects.create(name=j.name, next_run=j.next_after(now) if j.at is not None else now)
    return ScheduledJob.objects.filter(name__in=JOBS.keys())


def run_job(name, force=False, now=None):
    """Lance une tâche si elle est due (ou tout de suite avec force). Renvoie (lancée, résultat)."""
    ScheduledJob = _model()
    j = JOBS[name]
    sync()
    now = now or timezone.now()
    q = ScheduledJob.objects.filter(name=name).filter(Q(running_since__isnull=True) | Q(running_since__lt=now - LOCK_TIMEOUT))
    if not force:
        q = q.filter(enabled=True).filter(Q(next_run__isnull=True) | Q(next_run__lte=now))
    if not q.update(running_since=now):  # réservation : une seule exécution à la fois, même avec plusieurs processus
        return False, None
    start = _time.monotonic()
    ok, result = True, ""
    try:
        out = j.func()
        result = "" if out is None else str(out)
    except Exception as exc:  # la tâche suivante doit quand même tourner
        ok, result = False, redact(f"{type(exc).__name__}: {exc}")
        log.exception("Tâche planifiée %s : %s", name, redact(exc))
    ScheduledJob.objects.filter(name=name).update(
        running_since=None, last_run=now, last_ok=ok, last_result=result[:500],
        last_duration=round(_time.monotonic() - start, 2), next_run=j.next_after(timezone.now()),
        runs=F("runs") + 1)
    return True, result


def run_due(now=None):
    """Lance toutes les tâches dues. Renvoie la liste des tâches lancées."""
    done = []
    for name in list(JOBS):
        try:
            ran, _ = run_job(name, now=now)
        except Exception as exc:  # pragma: no cover  (base indisponible, migration pas faite…)
            log.warning("Planificateur : %s", redact(exc))
            return done
        if ran:
            done.append(name)
    return done


def run_all():
    """Lance toutes les tâches maintenant (commande run_tasks)."""
    return {name: run_job(name, force=True)[1] for name in list(JOBS)}


def tick():
    """Appelé après chaque requête : au plus une vérification par minute (et par processus)."""
    if not getattr(settings, "SCHEDULER_ON_REQUEST", True):
        return []
    if not cache.add("miel-scheduler-tick", 1, TICK_EVERY):
        return []
    return run_due()


def on_request_finished(sender, **kwargs):
    try:
        tick()
    except Exception as exc:  # pragma: no cover  le site ne doit jamais tomber à cause du planificateur
        log.warning("Planificateur : %s", redact(exc))


# --------------------------------------------------------------------------- les tâches de Miel

@job("alerter", "⏰ Alerter : rappels, budget, réponses", every=timedelta(minutes=15))
def _alerter():
    from events.models import Event
    from events.services import alerter
    total = sum(alerter.run_for_event(e) for e in Event.objects.all())
    return f"{total} alerte(s) envoyée(s)"


@job("offers", "💎 Offres : fin d'essai et avertissements", every=timedelta(minutes=15))
def _offers():
    from django.utils import timezone
    from events.models import Event
    from events.services import offers
    soon = timezone.now() + timedelta(days=2, minutes=5)
    total = sum(offers.check_time(e) for e in Event.objects.filter(offer="essai", trial_ends_at__lte=soon))
    return f"{total} avertissement(s)"


@job("moments", "✨ Moments forts : photos manquantes", every=timedelta(minutes=5))
def _moments():
    from events.models import Event
    from events.services import alerter
    total = sum(alerter.check_scheduled_moments(e) for e in Event.objects.filter(moments__scheduled_at__isnull=False).distinct())
    return f"{total} alerte(s)"


@job("trash", "🗑 Corbeille et comptes non activés", at=time(3, 10))
def _trash():
    from events.services import trash, verify
    from events.models import Notification
    n = trash.purge_expired()
    u = verify.purge_unverified()
    old = Notification.objects.filter(read_at__lt=timezone.now() - timedelta(days=60)).delete()[0]
    return f"{n} événement(s) supprimé(s), {u} compte(s) non activé(s) effacé(s), {old} notification(s) lue(s) effacée(s)"


@job("ai_suggestions", "🤖 IA : propositions de réponses pour l'aide", at=time(4, 20))
def _ai():
    from events.services import ai
    if not ai.enabled():
        return "IA désactivée"
    return f"{ai.make_suggestions()} proposition(s) à valider"


@job("telegram_poll", "📲 Telegram : liaisons (sans webhook)", every=timedelta(minutes=1))
def _telegram():
    from events.config import cfg
    from events.services import telegram_link
    if not cfg("TELEGRAM_BOT_TOKEN"):
        return "Pas de bot configuré"
    if cfg("TELEGRAM_WEBHOOK_SECRET"):
        return "Webhook actif : rien à relever"
    if not telegram_link.probe():
        return "Telegram injoignable depuis ce serveur (hébergement gratuit ?)"
    row = _model().objects.get(name="telegram_poll")
    offset = (row.state or {}).get("offset")
    new = telegram_link.poll_once(offset)
    if new and new != offset:
        _model().objects.filter(name="telegram_poll").update(state={"offset": new})
    return "Relève faite"
