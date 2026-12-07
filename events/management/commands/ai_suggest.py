"""Demande à l'IA des propositions de réponses (questions sans réponse, réponses IA notées 👎).

    python manage.py ai_suggest --limit 10

Les propositions attendent ta validation dans l'admin → 💡 Propositions de l'IA.
"""
from django.core.management.base import BaseCommand

from events.services.ai import make_suggestions


class Command(BaseCommand):
    help = "Prépare des propositions de réponses avec l'IA (à valider dans l'admin)."

    def add_arguments(self, parser):
        parser.add_argument("--limit", type=int, default=10)

    def handle(self, limit=10, **kw):
        self.stdout.write(f"{make_suggestions(limit)} proposition(s) prête(s) dans l'admin.")
