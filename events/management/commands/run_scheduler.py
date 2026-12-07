"""Fait tourner le planificateur de Miel en continu (hébergement avec processus permanent).

    python manage.py run_scheduler

Sur PythonAnywhere : onglet « Tasks » → « Always-on task » (compte payant). Avec cette commande,
on peut mettre SCHEDULER_ON_REQUEST=0 dans le .env : les visites n'ont plus besoin de déclencher les tâches.
"""
import time

from django.core.management.base import BaseCommand
from django.db import close_old_connections

from events import scheduler


class Command(BaseCommand):
    help = "Planificateur de Miel en continu (vérifie les tâches dues toutes les 30 secondes)."

    def add_arguments(self, parser):
        parser.add_argument("--every", type=int, default=30, help="Secondes entre deux vérifications")

    def handle(self, *args, **opts):
        self.stdout.write("Planificateur Miel démarré : " + ", ".join(j.label for j in scheduler.JOBS.values()))
        while True:
            close_old_connections()
            for name in scheduler.run_due():
                self.stdout.write(f"✓ {scheduler.JOBS[name].label}")
            time.sleep(max(5, opts["every"]))
