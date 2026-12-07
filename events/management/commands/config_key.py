"""Crée la clé de chiffrement de la page « Configuration de Miel ».

    python manage.py config_key           # affiche une nouvelle clé
    python manage.py config_key --write   # l'ajoute à la fin du .env (si elle n'y est pas déjà)
"""
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from events.crypto import new_key


class Command(BaseCommand):
    help = "Crée la clé CONFIG_KEY qui chiffre les secrets de la page Configuration."

    def add_arguments(self, parser):
        parser.add_argument("--write", action="store_true", help="Ajoute la clé au fichier .env")

    def handle(self, write=False, **kw):
        key = new_key()
        if not write:
            self.stdout.write(f"CONFIG_KEY={key}")
            return
        env = settings.BASE_DIR / ".env"
        text = env.read_text() if env.exists() else ""
        if any(line.strip().startswith("CONFIG_KEY=") for line in text.splitlines()):
            raise CommandError("Il y a déjà une CONFIG_KEY dans .env : je n'y touche pas (la changer rendrait les secrets illisibles).")
        with env.open("a") as f:
            f.write(("" if text.endswith("\n") or not text else "\n") + f"CONFIG_KEY={key}\n")
        self.stdout.write(self.style.SUCCESS("CONFIG_KEY ajoutée au .env. Fais un Reload, et garde une copie de cette clé en lieu sûr :"))
        self.stdout.write(key)
