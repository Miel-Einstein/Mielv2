"""Lance tout de suite les tâches de fond de Miel (planificateur intégré, voir events/scheduler.py).

Normalement inutile : les tâches se lancent toutes seules grâce aux visites du site.
    python manage.py run_tasks              # toutes les tâches, maintenant
    python manage.py run_tasks --alerter    # seulement l'Alerter
    python manage.py run_tasks --moments    # seulement les moments forts
    python manage.py run_tasks --due        # seulement celles dont l'heure est venue
"""
from django.core.management.base import BaseCommand

from events import scheduler


class Command(BaseCommand):
    help = "Exécute les tâches de fond de Miel (Alerter, moments forts, corbeille, IA, Telegram)."

    def add_arguments(self, parser):
        parser.add_argument("--alerter", action="store_true", help="Seulement l'Alerter")
        parser.add_argument("--moments", action="store_true", help="Seulement la vérification des moments")
        parser.add_argument("--due", action="store_true", help="Seulement les tâches dont l'heure est venue")

    def handle(self, *args, **opts):
        if opts["due"]:
            done = scheduler.run_due()
            self.stdout.write("Lancées : " + (", ".join(done) or "aucune (rien n'était dû)"))
            return
        names = [n for n, flag in (("alerter", "alerter"), ("moments", "moments")) if opts[flag]] or list(scheduler.JOBS)
        for name in names:
            _, result = scheduler.run_job(name, force=True)
            self.stdout.write(f"{scheduler.JOBS[name].label} : {result}")
