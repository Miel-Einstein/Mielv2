"""Corbeille des événements : suppression douce, restauration, purge définitive (fichiers compris), copie zip."""
import csv
import io
import logging
import zipfile
from datetime import timedelta

from django.db import router, transaction
from django.db.models import FileField
from django.db.models.deletion import Collector
from django.utils import timezone

from events.models import TRASH_DAYS, Event

log = logging.getLogger(__name__)


def trash(event):
    event.deleted_at = timezone.now()
    event.save(update_fields=["deleted_at"])
    # Les groupes Telegram restent liés : ils reprennent si l'événement est restauré.
    # Rien n'est envoyé entre-temps, car les envois passent par Event.objects (corbeille exclue).


def restore(event):
    event.deleted_at = None
    event.save(update_fields=["deleted_at"])


def days_left(event):
    if not event.deleted_at:
        return None
    left = event.deleted_at + timedelta(days=TRASH_DAYS) - timezone.now()
    return max(0, left.days + (1 if left.seconds else 0))


def _files_of(obj):
    for f in obj._meta.get_fields():
        if isinstance(f, FileField):
            value = getattr(obj, f.name, None)
            if value and value.name:
                yield value


def purge(event):
    """Supprime définitivement l'événement, tout ce qui en dépend et les fichiers sur le disque."""
    collector = Collector(using=router.db_for_write(Event))
    collector.collect([event])
    files = []
    for model, instances in collector.data.items():
        if model._meta.label == "events.Song":  # le catalogue de musique est partagé : jamais supprimé
            continue
        for obj in instances:
            files.extend((f.storage, f.name) for f in _files_of(obj))
    with transaction.atomic():
        event.delete()
    for storage, name in files:
        try:
            storage.delete(name)
        except Exception as exc:  # pragma: no cover
            log.warning("Fichier non supprimé %s : %s", name, exc)
    return len(files)


def purge_expired():
    limit = timezone.now() - timedelta(days=TRASH_DAYS)
    n = 0
    for ev in Event.all_objects.filter(deleted_at__lt=limit):
        purge(ev)
        n += 1
    return n


def _needs(n):
    n = n or {}
    parts = [label for key, label in (("hearing", "audition"), ("mobility", "mobilité"), ("sight", "vue")) if n.get(key)]
    if n.get("sign_language"):
        parts.append("langue des signes : " + n["sign_language"])
    parts += [n[k] for k in ("diet", "other") if n.get(k)]
    return " ; ".join(parts)


def _name(value):
    if isinstance(value, dict):
        return value.get("fr") or next(iter(value.values()), "")
    return value or ""


def purge_expired_throttled():
    """Sur un hébergement sans tâches planifiées : la purge passe au plus une fois par heure, à l'ouverture de l'accueil."""
    from django.core.cache import cache
    if cache.add("miel:purge-trash", 1, 3600):
        try:
            from events.services.verify import purge_unverified
            purge_unverified()
            return purge_expired()
        except Exception as exc:  # pragma: no cover
            log.warning("Purge de la corbeille : %s", exc)
    return 0


def export_zip(event):
    """Copie à garder : invités et vœux en CSV (lisibles dans Excel), et toutes les photos de l'événement."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        def csv_file(name, header, rows):
            s = io.StringIO()
            s.write("﻿")  # accents corrects dans Excel
            w = csv.writer(s, delimiter=";")
            w.writerow(header)
            w.writerows(rows)
            z.writestr(name, s.getvalue())

        csv_file("invites.csv", ["Prénom", "Nom", "E-mail", "Téléphone", "Pays", "Présent", "Catégorie", "Accompagnants", "Enfants", "Arrivé", "Message", "Besoins"],
                 [[g.first_name, g.last_name, g.email, g.phone, g.country, "oui" if g.attending else "non",
                   _name(g.category.name) if g.category_id else "",
                   ", ".join(c.first_name for c in g.companions.all()), ", ".join(c.first_name for c in g.children.all()),
                   "oui" if g.arrived else "", g.message, _needs(g.needs)] for g in event.guests.all().select_related("category")])
        csv_file("voeux.csv", ["Auteur", "Vœu", "Date", "Masqué"],
                 [[w.author_name, w.text, timezone.localtime(w.created_at).strftime("%d/%m/%Y %H:%M"), "oui" if w.hidden else ""]
                  for w in event.wishes.all()])
        collector = Collector(using=router.db_for_write(Event))
        collector.collect([event])
        seen = set()
        for model, instances in collector.data.items():
            if model._meta.label == "events.Song":
                continue
            for obj in instances:
                for f in _files_of(obj):
                    if f.name in seen:
                        continue
                    seen.add(f.name)
                    try:
                        with f.storage.open(f.name, "rb") as fh:
                            z.writestr("photos/" + f.name.replace("/", "_"), fh.read())
                    except Exception:  # fichier absent du disque : on continue
                        pass
    return buf.getvalue()
