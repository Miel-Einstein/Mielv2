"""Modèles de Miel v2.

Principes :
- Les textes que l'organisateur personnalise sont des JSONField
  {"fr": "...", "en": "...", ...} : une valeur par langue de l'événement.
- Le plan de table garde, pour chaque table, une liste de « clés de personne »
  (voir events.services.seating.person_key) : c'est simple à éditer depuis
  l'interface glisser-déposer et à recalculer quand un RSVP change.
"""
import secrets
import uuid
from datetime import datetime, time, timedelta

from django.conf import settings

from events.config import cfg
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify


def new_token():
    return secrets.token_urlsafe(16)


def t(value, lang, fallback="fr"):
    """Renvoie la traduction d'un champ JSON multilingue."""
    if isinstance(value, str):
        return value
    if not value:
        return ""
    return value.get(lang) or value.get(fallback) or next(iter(value.values()), "")


class EventType(models.TextChoices):
    MARIAGE = "mariage", "Mariage"
    ANNIVERSAIRE = "anniversaire", "Anniversaire"
    BAPTEME = "bapteme", "Baptême"
    DINER = "diner", "Dîner au restaurant"
    ENTREPRISE = "entreprise", "Événement d'entreprise"


SERVICE_CHOICES = [
    ("carte", "Carte d'invitation & RSVP"),
    ("cadeaux", "Liste de cadeaux"),
    ("tables", "Plan de table"),
    ("alerter", "Alerter (rappels & budget)"),
    ("mur", "Mur des vœux & photos"),
    ("moments", "Moments forts"),
    ("site", "Site du mariage"),
]
CARD_TEMPLATES = [("botanique", "Botanique"), ("moderne", "Moderne"), ("rose", "Rose romantique"), ("luxe", "Luxe doré"), ("scandinave", "Minimaliste scandinave")]
SITE_TEMPLATES = [("A", "Botanical Editorial"), ("B", "Modern Romance"), ("C", "Luxe Romantique")]


class Song(models.Model):
    """Catalogue de musiques géré uniquement par le concepteur (admin)."""

    title = models.CharField(max_length=200)
    artist = models.CharField(max_length=200, default="Miel Production")
    audio_file = models.FileField(upload_to="songs/", blank=True, help_text="MP3 joué en musique d'ambiance")
    youtube_url = models.URLField(blank=True)
    spotify_url = models.URLField(blank=True)
    cover = models.ImageField(upload_to="songs/covers/", blank=True)
    active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "title"]

    def __str__(self):
        return self.title


class ActiveEventManager(models.Manager):
    """Événements visibles : ceux qui ne sont pas dans la corbeille."""

    def get_queryset(self):
        return super().get_queryset().filter(deleted_at__isnull=True)


TRASH_DAYS = 30  # jours passés dans la corbeille avant suppression définitive


class Event(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="events")
    deleted_at = models.DateTimeField(null=True, blank=True, db_index=True, help_text="Dans la corbeille depuis cette date")
    slug = models.SlugField(max_length=80, unique=True)
    type = models.CharField(max_length=20, choices=EventType.choices, default=EventType.MARIAGE)
    title = models.JSONField(default=dict, blank=True)
    subtitle = models.JSONField(default=dict, blank=True)
    date = models.DateField(null=True, blank=True)
    start_time = models.TimeField(default=time(15, 0))
    timezone = models.CharField(max_length=64, default="Europe/Rome")
    languages = models.JSONField(default=list, blank=True)
    services = models.JSONField(default=list, blank=True)
    card_template = models.CharField(max_length=20, choices=CARD_TEMPLATES, default="botanique")
    site_template = models.CharField(max_length=2, choices=SITE_TEMPLATES, default="A")
    cover_image = models.ImageField(upload_to="events/covers/", blank=True)
    cover_image_2 = models.ImageField(upload_to="events/covers/", blank=True)
    # Cadrage des photos de couverture : {"cover_image": {"x": 0-100, "y": 0-100, "z": 1-3}, "cover_image_2": {...}}
    cover_focus = models.JSONField(default=dict, blank=True)
    # Textes facultatifs des cartes « photo » (Luxe doré, Minimaliste) : {lang: texte}
    card_message = models.JSONField(default=dict, blank=True)
    card_theme = models.JSONField(default=dict, blank=True)
    # Section « Les mariés » (modèle C) : {"p1": {"name": "", "text": {lang: ...}}, "p2": {...}}
    couple = models.JSONField(default=dict, blank=True)
    # Fond des pages du site : {"mode": default|color|gradient|image, "c1", "c2", "veil": 0-85, "tone": light|dark, "scope": site|all}
    site_bg = models.JSONField(default=dict, blank=True)
    site_bg_image = models.ImageField(upload_to="events/backgrounds/", blank=True)
    # En-tête du plan de table : {"monogram": "", "stats": true, "texts": {lang: {"title", "tagline", "names", "place"}}}
    plan_header = models.JSONField(default=dict, blank=True)
    partner1_image = models.ImageField(upload_to="events/couple/", blank=True)
    partner2_image = models.ImageField(upload_to="events/couple/", blank=True)
    # Enfants
    kids_invited = models.BooleanField(default=True)
    kids_table = models.BooleanField(default=False)
    age_with_parents = models.PositiveSmallIntegerField(default=4, help_text="En dessous : avec les parents")
    age_kids_max = models.PositiveSmallIntegerField(default=12, help_text="Jusqu'à cet âge : table des enfants")
    baby_chair = models.BooleanField(default=False, help_text="Les tout-petits comptent pour une chaise")
    supervisor_name = models.CharField(max_length=120, blank=True)
    max_companions = models.PositiveSmallIntegerField(default=3)
    # RSVP
    ask_languages = models.BooleanField(default=True)
    access_needs = models.JSONField(default=list, blank=True,
                                    help_text="Besoins demandés dans le RSVP (vide = la question n'est pas posée) : hearing, mobility, sight, diet, other")
    conversation_languages = models.JSONField(default=list, blank=True, help_text="Langues proposées pour la conversation à table")
    # Alerter
    budget = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    currency = models.CharField(max_length=8, default="€")
    guest_target = models.PositiveIntegerField(default=0)
    # Musique, partage
    song = models.ForeignKey(Song, null=True, blank=True, on_delete=models.SET_NULL)
    live_url = models.URLField("Direct vidéo", blank=True, max_length=500, help_text="Lien YouTube, Vimeo ou Facebook du direct (cérémonie, fête), montré sur l'écran, le site et le mur")
    telegram_chat_id = models.CharField(max_length=64, blank=True, help_text="Ancien champ (un seul groupe) : remplacé par TelegramChannel")
    # Jeton à coller dans un groupe ou un canal Telegram pour le relier à l'événement (64 caractères hexadécimaux)
    telegram_token = models.CharField(max_length=64, blank=True, db_index=True)
    social_links = models.JSONField(default=dict, blank=True)
    share_token = models.CharField(max_length=40, default=new_token, unique=True)

    objects = ActiveEventManager()      # partout dans le site : la corbeille est invisible
    all_objects = models.Manager()      # admin, corbeille, purge
    table_config = models.JSONField(default=dict, blank=True, help_text="Dernière configuration du plan : nombre de tables, places, tables particulières")
    # Offre (voir events/services/offers.py) : essai 5 jours / 5 invités, puis forfait payé une fois
    offer = models.CharField("Offre", max_length=20, default="essai", choices=[
        ("essai", "Essai gratuit"), ("fete", "Fête"), ("grande_fete", "Grande fête"), ("mariage_essentiel", "Mariage Essentiel"),
        ("mariage_complet", "Mariage Complet"), ("mariage_prestige", "Mariage Prestige"), ("entreprise", "Entreprise"),
        ("pro", "Miel Pro"), ("beta", "Bêta (créé avant les offres)")])
    client_token = models.CharField("Accès client", max_length=40, blank=True, db_index=True,
                                    help_text="Lien de suivi pour le client d'un pro (lecture seule)")
    trial_ends_at = models.DateTimeField("Fin de l'essai", null=True, blank=True)
    extra_guests = models.PositiveIntegerField("Invitations en plus", default=0)
    extras = models.JSONField("Petits plus achetés", default=list, blank=True, help_text="carte_premium, print")
    offer_log = models.JSONField(default=list, blank=True, help_text="Avertissements d'offre déjà envoyés")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title_in("fr") or self.slug

    def save(self, *args, **kwargs):
        if self.offer == "essai" and not self.trial_ends_at:
            self.trial_ends_at = timezone.now() + timedelta(days=5)
        if not self.slug:
            base = slugify(t(self.title, "fr")) or "evenement"
            self.slug = f"{base[:60]}-{uuid.uuid4().hex[:6]}"
        if not self.languages:
            self.languages = ["fr"]
        if not self.services:
            self.services = ["carte"]
        super().save(*args, **kwargs)

    # --- aides ---
    def title_in(self, lang):
        return t(self.title, lang)

    def subtitle_in(self, lang):
        return t(self.subtitle, lang)

    def has(self, service):
        return service in (self.services or [])

    @property
    def is_wedding(self):
        return self.type == EventType.MARIAGE

    @property
    def site_enabled(self):
        return self.is_wedding and self.has("site")

    def start_datetime(self):
        if not self.date:
            return None
        from zoneinfo import ZoneInfo

        return datetime.combine(self.date, self.start_time, tzinfo=ZoneInfo(self.timezone))

    def due_date(self, offset_days):
        if not self.date:
            return None
        return self.date + timedelta(days=offset_days)

    def public_url(self, name="rsvp", **kwargs):
        return cfg("SITE_URL") + reverse(name, kwargs={"slug": self.slug, **kwargs})


class Venue(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="venues")
    order = models.PositiveSmallIntegerField(default=0)
    name = models.JSONField(default=dict)
    kind = models.CharField(max_length=20, default="ceremonie", choices=[("ceremonie", "Cérémonie"), ("reception", "Réception"), ("autre", "Autre")])
    start = models.TimeField(null=True, blank=True)
    end = models.TimeField(null=True, blank=True)
    address = models.CharField(max_length=255, blank=True)
    lat = models.FloatField(null=True, blank=True)
    lng = models.FloatField(null=True, blank=True)
    image = models.ImageField(upload_to="events/venues/", blank=True)
    parking = models.CharField(max_length=255, blank=True)
    entrance = models.CharField(max_length=255, blank=True)
    landmark = models.CharField(max_length=255, blank=True)
    contact = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["order", "start"]


class StoryStep(models.Model):
    """Étapes de l'histoire du couple : dynamiques (ajout, retrait, ordre)."""

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="story")
    order = models.PositiveSmallIntegerField(default=0)
    title = models.JSONField(default=dict)
    text = models.JSONField(default=dict, blank=True)
    image = models.ImageField(upload_to="events/story/", blank=True)

    class Meta:
        ordering = ["order", "id"]


class TelegramChannel(models.Model):
    """Groupe ou canal Telegram relié à un événement : il reçoit en direct les photos du mur des vœux."""

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="telegram_channels")
    chat_id = models.CharField(max_length=64)
    title = models.CharField(max_length=255, blank=True)
    kind = models.CharField(max_length=20, blank=True, help_text="group, supergroup ou channel")
    active = models.BooleanField(default=True)
    linked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [("event", "chat_id")]
        ordering = ["linked_at"]

    def __str__(self):
        return self.title or self.chat_id


class GalleryImage(models.Model):
    """Galerie photos du site (modèle C)."""

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="gallery")
    image = models.ImageField(upload_to="events/gallery/")
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]


def focus_of(event, field):
    """Cadrage d'une photo de couverture, borné : x et y en %, zoom de 1 à 3."""
    f = (event.cover_focus or {}).get(field) or {}
    clamp = lambda v, a, b, d: max(a, min(b, float(v))) if isinstance(v, (int, float)) else d
    return {"x": clamp(f.get("x"), 0, 100, 50), "y": clamp(f.get("y"), 0, 100, 50), "z": clamp(f.get("z"), 1, 3, 1)}


class Category(models.Model):
    """Catégorie d'invités, choisie (une seule) par chaque invité au RSVP."""

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="categories")
    order = models.PositiveSmallIntegerField(default=0)
    name = models.JSONField(default=dict)
    is_honor = models.BooleanField(default=False, help_text="Placée automatiquement à la table d'honneur")
    color = models.CharField(max_length=9, default="#e9a83b")

    class Meta:
        ordering = ["order", "id"]


class Guest(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="guests")
    first_name = models.CharField(max_length=80)
    last_name = models.CharField(max_length=80, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=40, blank=True)
    country = models.CharField(max_length=80, blank=True)
    attending = models.BooleanField(default=True)
    category = models.ForeignKey(Category, null=True, blank=True, on_delete=models.SET_NULL)
    languages = models.JSONField(default=list, blank=True, help_text="Langues de conversation (vide = langue de navigation)")
    nav_language = models.CharField(max_length=5, default="fr")
    needs = models.JSONField(default=dict, blank=True, help_text="Besoins indiqués au RSVP (audition, mobilité, vue, alimentation, autre)")
    message = models.TextField(blank=True)
    token = models.CharField(max_length=40, unique=True, default=new_token)
    arrived = models.BooleanField(default=False)
    arrived_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return self.full_name

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    def table_languages(self):
        return self.languages or [self.nav_language]


class Companion(models.Model):
    guest = models.ForeignKey(Guest, on_delete=models.CASCADE, related_name="companions")
    first_name = models.CharField(max_length=80)

    class Meta:
        ordering = ["id"]


class Child(models.Model):
    guest = models.ForeignKey(Guest, on_delete=models.CASCADE, related_name="children")
    first_name = models.CharField(max_length=80)
    age = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["id"]


class Visitor(models.Model):
    """Personne arrivée sur le mur sans sa carte : nom saisi une seule fois."""

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="visitors")
    name = models.CharField(max_length=120)
    token = models.CharField(max_length=40, unique=True, default=new_token)
    created_at = models.DateTimeField(auto_now_add=True)


class Wish(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="wishes")
    author_name = models.CharField(max_length=120)
    author_token = models.CharField(max_length=40, db_index=True)
    text = models.TextField(max_length=600, blank=True)
    gif = models.JSONField(default=dict, blank=True, help_text="GIF GIPHY choisi par l'invité : id, url, largeur, hauteur")
    hidden = models.BooleanField(default=False, help_text="Masqué par l'organisateur")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class Reaction(models.Model):
    EMOJIS = ["❤️", "😂", "🥂", "🙏", "🎉"]
    wish = models.ForeignKey(Wish, on_delete=models.CASCADE, related_name="reactions")
    token = models.CharField(max_length=40)
    emoji = models.CharField(max_length=8)

    class Meta:
        unique_together = [("wish", "token", "emoji")]


class Moment(models.Model):
    TYPES = [("reveal", "Compte à rebours + photo"), ("message", "Message surprise"), ("clock", "Compte à rebours vers une heure")]
    STATUS = [("ready", "Prêt"), ("launched", "Lancé")]
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="moments")
    order = models.PositiveSmallIntegerField(default=0)
    title = models.JSONField(default=dict)
    kind = models.CharField(max_length=10, choices=TYPES, default="reveal")
    message = models.JSONField(default=dict, blank=True)
    duration = models.PositiveSmallIntegerField(default=10, help_text="Secondes de compte à rebours")
    scheduled_at = models.DateTimeField(null=True, blank=True, help_text="Pour un lancement à heure fixe (ex. minuit)")
    photo = models.ImageField(upload_to="events/moments/", blank=True)
    effect = models.CharField(max_length=20, default="confetti", choices=[("confetti", "Confettis"), ("hearts", "Cœurs"), ("fireworks", "Feux d'artifice")])
    song = models.ForeignKey(Song, null=True, blank=True, on_delete=models.SET_NULL)
    status = models.CharField(max_length=10, choices=STATUS, default="ready")
    ends_at = models.DateTimeField(null=True, blank=True)
    launched_as_message = models.BooleanField(default=False)

    class Meta:
        ordering = ["order", "id"]

    @property
    def needs_photo(self):
        return self.kind == "reveal" and not self.photo


class Role(models.Model):
    """Rôle dynamique : un ensemble de tâches confiées à des contacts."""

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="roles")
    name = models.CharField(max_length=120)
    active = models.BooleanField(default=True)
    contacts = models.ManyToManyField("Contact", blank=True, related_name="roles")

    class Meta:
        ordering = ["id"]


class Contact(models.Model):
    """Personne déléguée : reçoit seulement des e-mails / messages, sans accès au site."""

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="contacts")
    name = models.CharField(max_length=120)
    title = models.CharField(max_length=120, blank=True, help_text="Ex. Témoin du marié")
    emails = models.JSONField(default=list, blank=True)
    whatsapp_numbers = models.JSONField(default=list, blank=True)
    telegram_chat_id = models.CharField(max_length=64, blank=True)
    language = models.CharField(max_length=5, default="fr")
    consent = models.BooleanField(default=False, help_text="Accord pour recevoir des messages (obligatoire pour WhatsApp)")


class AlerterItem(models.Model):
    KINDS = [("task", "Tâche"), ("auto", "Contrôle automatique")]
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="alerter_items")
    title = models.CharField(max_length=200)
    due_offset_days = models.IntegerField(default=-30, help_text="Jours par rapport à l'événement (négatif = avant)")
    base_offset = models.IntegerField(null=True, blank=True, help_text="Échéance du modèle de départ ; vide = date choisie à la main (jamais recalculée)")
    price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    done = models.BooleanField(default=False)
    active = models.BooleanField(default=True)
    role = models.ForeignKey(Role, null=True, blank=True, on_delete=models.SET_NULL, related_name="tasks")
    kind = models.CharField(max_length=10, choices=KINDS, default="task")
    last_sent_on = models.DateField(null=True, blank=True)
    due_at = models.DateTimeField(null=True, blank=True, help_text="Date et heure choisies à la main (ne bougent plus) ; vide = calcul automatique")
    reminders = models.JSONField(default=list, blank=True, help_text="Moments des rappels, en minutes avant l'échéance (vide = 1 semaine, 1 jour et à l'heure)")

    DEFAULT_REMINDERS = [10080, 1440, 0]
    REMINDER_CHOICES = [10080, 4320, 1440, 180, 60, 0]
    DEFAULT_HOUR = 9  # heure des échéances calculées automatiquement

    class Meta:
        ordering = ["due_offset_days", "id"]

    @property
    def is_auto(self):
        return self.base_offset is not None and self.due_at is None

    def reminder_list(self):
        return [int(m) for m in (self.reminders or self.DEFAULT_REMINDERS)]

    def due_datetime(self):
        """Échéance complète (date + heure, fuseau du site), ou None si l'événement n'a pas encore de date."""
        from datetime import datetime, time as dtime
        if self.due_at:
            return self.due_at
        if not self.event.date:
            return None
        d = self.event.date + timedelta(days=self.due_offset_days)
        return timezone.make_aware(datetime.combine(d, dtime(self.DEFAULT_HOUR, 0)))

    @property
    def due_date(self):
        dt = self.due_datetime()
        return timezone.localtime(dt).date() if dt else None


class AlertLog(models.Model):
    """Trace des alertes envoyées (évite les doublons, affichée au panneau)."""

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="alert_logs")
    key = models.CharField(max_length=120)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [("event", "key")]
        ordering = ["-created_at"]


class Table(models.Model):
    KINDS = [("std", "Standard"), ("honor", "Table d'honneur"), ("kids", "Table des enfants")]
    SHAPES = [("round", "Ronde"), ("rect", "Rectangulaire")]
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="tables")
    order = models.PositiveSmallIntegerField(default=0)
    name = models.CharField(max_length=120, blank=True)
    capacity = models.PositiveSmallIntegerField(default=8)
    kind = models.CharField(max_length=6, choices=KINDS, default="std")
    shape = models.CharField(max_length=6, choices=SHAPES, default="round")
    seats = models.JSONField(default=list, help_text="Liste de clés de personne (ou null), longueur = capacité")
    quote = models.CharField(max_length=200, blank=True, help_text="Citation ou verset affiché sur le plan")
    quote_ref = models.CharField(max_length=60, blank=True)

    class Meta:
        ordering = ["order", "id"]

    def label(self):
        return self.name or f"Table {self.order + 1}"


class BotSession(models.Model):
    """Progression du bot organisateur : reprise exacte après une pause."""

    event = models.OneToOneField(Event, on_delete=models.CASCADE, related_name="bot")
    step = models.CharField(max_length=40, default="accueil")
    log = models.JSONField(default=list, blank=True)
    paused = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)


# --------------------------------------------------------------------------
# Liste de cadeaux (reprise du gestionnaire existant)
# --------------------------------------------------------------------------
class DeliveryOption(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="delivery_options")
    name = models.CharField(max_length=120)


class Gift(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="gifts")
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    link = models.URLField(blank=True)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["id"]

    @property
    def quantity_reserved(self):
        return sum(r.quantity for r in self.reservations.all())


class GiftReservation(models.Model):
    gift = models.ForeignKey(Gift, on_delete=models.CASCADE, related_name="reservations")
    full_name = models.CharField(max_length=160)
    token = models.CharField(max_length=40, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    delivery_option = models.ForeignKey(DeliveryOption, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(default=timezone.now)


class UserSettings(models.Model):
    """Préférences de l'organisateur : palette de fond et langue de l'interface Miel."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="miel_settings")
    theme = models.CharField(max_length=20, default="cacao")
    ui_lang = models.CharField(max_length=5, blank=True, default="")
    telegram_chat_id = models.CharField(max_length=64, blank=True, help_text="Discussion privée avec le bot : l'organisateur y reçoit ses alertes")
    telegram_link_token = models.CharField(max_length=40, blank=True)


class TermsAcceptance(models.Model):
    """Acceptation des conditions d'utilisation à l'inscription."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="terms")
    version = models.CharField(max_length=20, default="2026-11")
    accepted_at = models.DateTimeField(auto_now_add=True)


class HelpEntry(models.Model):
    """Réponse de l'aide de l'assistant (modifiable dans l'admin, active tout de suite)."""

    key = models.SlugField(max_length=60, unique=True, null=True, blank=True, help_text="Réponses de départ de Miel ; vide pour celles créées dans l'admin")
    category = models.CharField(max_length=30, blank=True)
    context = models.CharField(max_length=40, blank=True, help_text="Écran où la réponse est la plus utile : bot:<étape>, panel, tables, gifts… (vide = partout)")
    keywords = models.TextField(blank=True, help_text="Mots-clés et synonymes, toutes langues, séparés par des espaces")
    question = models.JSONField(default=dict, help_text='Par langue, ex. {"fr": "…", "en": "…"}')
    answer = models.JSONField(default=dict, help_text="Par langue")
    actions = models.JSONField(default=list, blank=True, help_text='Boutons, ex. [{"label": {"fr": "Aller à l\'étape"}, "step": "photos"}]')
    active = models.BooleanField(default=True)
    hits = models.PositiveIntegerField(default=0)
    helpful = models.PositiveIntegerField(default=0)
    not_helpful = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["category", "id"]
        verbose_name = "réponse de l'aide"
        verbose_name_plural = "aide : réponses"

    def __str__(self):
        return self.question.get("fr") or next(iter(self.question.values()), "") or self.key or str(self.pk)


class UnansweredQuestion(models.Model):
    """Question à laquelle l'assistant n'a pas su répondre : à traiter dans l'admin."""

    text = models.CharField(max_length=500)
    normalized = models.CharField(max_length=500, db_index=True)
    lang = models.CharField(max_length=5, default="fr")
    context = models.CharField(max_length=40, blank=True)
    count = models.PositiveIntegerField(default=1)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    event = models.ForeignKey(Event, null=True, blank=True, on_delete=models.SET_NULL)
    first_at = models.DateTimeField(auto_now_add=True)
    last_at = models.DateTimeField(auto_now=True)
    resolved = models.ForeignKey(HelpEntry, null=True, blank=True, on_delete=models.SET_NULL, help_text="Réponse créée pour cette question")

    class Meta:
        ordering = ["resolved", "-count", "-last_at"]
        verbose_name = "question sans réponse"
        verbose_name_plural = "aide : questions sans réponse"

    def __str__(self):
        return self.text


class SiteConfig(models.Model):
    """Réglages de toute la plateforme, modifiables dans l'admin (une seule ligne, pk=1).

    Les champs *secret* sont chiffrés (events.crypto). Un champ vide = on prend la valeur du .env.
    """
    SECRETS = ("telegram_bot_token", "telegram_webhook_secret", "email_password", "whatsapp_token", "ai_api_key")

    site_url = models.URLField("Adresse publique du site", blank=True, help_text="ex. https://mieleinstein.pythonanywhere.com")
    # Telegram
    telegram_bot_token = models.TextField("Token du bot", blank=True)
    telegram_bot_username = models.CharField("Nom du bot (sans @)", max_length=64, blank=True)
    telegram_webhook_secret = models.TextField("Secret du webhook", blank=True)
    # E-mails
    email_host = models.CharField("Serveur SMTP", max_length=200, blank=True, help_text="Gmail : smtp.gmail.com")
    email_port = models.PositiveIntegerField("Port", null=True, blank=True, help_text="Gmail : 587")
    email_use_tls = models.BooleanField("TLS", default=True)
    email_user = models.CharField("Identifiant", max_length=200, blank=True, help_text="L'adresse Gmail de Miel")
    email_password = models.TextField("Mot de passe", blank=True, help_text="Gmail : le mot de passe d'application (16 lettres)")
    default_from_email = models.CharField("Expéditeur", max_length=200, blank=True, help_text="ex. Miel <miel.evenements@gmail.com>")
    # WhatsApp
    whatsapp_token = models.TextField("Token WhatsApp Business", blank=True)
    whatsapp_phone_id = models.CharField("ID du numéro WhatsApp", max_length=64, blank=True)
    # Assistant IA
    ai_enabled = models.BooleanField("Assistant IA activé", default=False)
    ai_api_key = models.TextField("Clé API Anthropic", blank=True)
    ai_model = models.CharField("Modèle", max_length=64, default="claude-haiku-5-5", blank=True)
    ai_daily_limit = models.PositiveSmallIntegerField("Questions IA max par utilisateur et par jour", default=30)
    # GIF
    giphy_api_key = models.CharField("Clé API GIPHY", max_length=120, blank=True,
                                     help_text="Clé publique : elle est envoyée aux téléphones des invités pour chercher les GIF.")

    updated_at = models.DateTimeField(auto_now=True)
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")

    class Meta:
        verbose_name = "⚙️ Configuration de Miel"
        verbose_name_plural = "⚙️ Configuration de Miel"

    def __str__(self):
        return "Configuration de Miel"

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    def secret(self, name):
        from events.crypto import decrypt
        return decrypt(getattr(self, name))[0]

    def set_secret(self, name, value):
        from events.crypto import encrypt
        setattr(self, name, encrypt(value.strip()) if value else "")

    def unreadable(self):
        """Secrets chiffrés avec une autre clé (CONFIG_KEY ou SECRET_KEY changée)."""
        from events.crypto import decrypt
        return [n for n in self.SECRETS if getattr(self, n) and not decrypt(getattr(self, n))[1]]


class EmailVerification(models.Model):
    """Lien d'activation envoyé à l'inscription : à usage unique, valable 24 h. On ne garde que son empreinte."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="email_verifications")
    token_hash = models.CharField(max_length=64, unique=True)
    lang = models.CharField(max_length=5, default="fr")
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)
    replaced = models.BooleanField(default=False, help_text="Annulé par un e-mail plus récent")

    class Meta:
        ordering = ["-created_at"]


class AIAnswer(models.Model):
    """Réponse rédigée par l'assistant IA : gardée pour suivre la qualité (👍/👎) et améliorer la base."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    event = models.ForeignKey(Event, null=True, blank=True, on_delete=models.SET_NULL)
    question = models.CharField(max_length=500)
    answer = models.TextField(blank=True)
    lang = models.CharField(max_length=5, default="fr")
    context = models.CharField(max_length=40, blank=True)
    entry = models.ForeignKey(HelpEntry, null=True, blank=True, on_delete=models.SET_NULL, help_text="Réponse de la base qui a servi")
    found = models.BooleanField(default=True)
    useful = models.BooleanField(null=True, blank=True)
    tokens_in = models.PositiveIntegerField(default=0)
    tokens_out = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "réponse de l'IA"
        verbose_name_plural = "🤖 Réponses de l'IA"


class HelpSuggestion(models.Model):
    """Proposition de réponse préparée par l'IA, à valider dans l'admin avant d'entrer dans la base."""
    KIND = [("new", "Nouvelle réponse"), ("update", "Amélioration d'une réponse")]
    STATUS = [("pending", "⏳ À valider"), ("approved", "✅ Publiée"), ("rejected", "❌ Rejetée")]
    kind = models.CharField(max_length=10, choices=KIND, default="new")
    status = models.CharField(max_length=10, choices=STATUS, default="pending", db_index=True)
    target = models.ForeignKey(HelpEntry, null=True, blank=True, on_delete=models.SET_NULL, related_name="suggestions",
                               help_text="Réponse à améliorer (si amélioration)")
    source_question = models.ForeignKey("UnansweredQuestion", null=True, blank=True, on_delete=models.SET_NULL, related_name="suggestions")
    source_answer = models.ForeignKey(AIAnswer, null=True, blank=True, on_delete=models.SET_NULL, related_name="suggestions")
    payload = models.JSONField(default=dict, help_text="key, category, context, keywords, question{langue}, answer{langue}")
    reason = models.TextField(blank=True, help_text="Pourquoi l'IA propose ce changement")
    created_at = models.DateTimeField(auto_now_add=True)
    decided_at = models.DateTimeField(null=True, blank=True)
    decided_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")

    class Meta:
        ordering = ["status", "-created_at"]
        verbose_name = "proposition de l'IA"
        verbose_name_plural = "💡 Propositions de l'IA"

    def __str__(self):
        q = (self.payload or {}).get("question") or {}
        return (q.get("fr") or next(iter(q.values()), "") or "Proposition")[:80]



class ScheduledJob(models.Model):
    """État d'une tâche planifiée (déclarée dans events/scheduler.py)."""

    name = models.CharField(max_length=60, primary_key=True)
    enabled = models.BooleanField("Active", default=True)
    next_run = models.DateTimeField("Prochain passage", null=True, blank=True)
    last_run = models.DateTimeField("Dernier passage", null=True, blank=True)
    last_ok = models.BooleanField("Réussie", null=True)
    last_result = models.CharField("Résultat", max_length=500, blank=True)
    last_duration = models.FloatField("Durée (s)", null=True, blank=True)
    runs = models.PositiveIntegerField("Passages", default=0)
    running_since = models.DateTimeField(null=True, blank=True)
    state = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name = "Tâche planifiée"
        verbose_name_plural = "Tâches planifiées"
        ordering = ["name"]

    def __str__(self):
        from events.scheduler import JOBS
        j = JOBS.get(self.name)
        return j.label if j else self.name


class Notification(models.Model):
    """Notification pour l'organisateur, affichée dans Miel (cloche et bulle de l'assistant)."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="miel_notifications")
    event = models.ForeignKey(Event, null=True, blank=True, on_delete=models.CASCADE, related_name="notifications")
    title = models.CharField(max_length=200)
    text = models.TextField(blank=True)
    url = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["user", "read_at"])]


class Purchase(models.Model):
    """Achat lié à un événement : forfait ou petit plus. Pas encore de paiement en ligne :
    l'achat reste « en attente » jusqu'à ce qu'un admin le marque payé (ou tout de suite si MIEL_DEMO_PAYMENTS)."""

    STATUS = [("pending", "En attente de paiement"), ("paid", "Payé"), ("cancelled", "Annulé")]
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="purchases")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="miel_purchases")
    kind = models.CharField(max_length=40, help_text="plan:<offre> ou extra:<plus10|extend|carte_premium|print>")
    label = models.CharField(max_length=120)
    amount_cents = models.PositiveIntegerField()
    discount = models.PositiveSmallIntegerField(default=0, help_text="Réduction en %")
    currency = models.CharField(max_length=3, default="EUR")
    status = models.CharField(max_length=10, choices=STATUS, default="pending")
    created_at = models.DateTimeField(default=timezone.now)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Achat"

    def __str__(self):
        return f"{self.label} · {self.amount_cents / 100:.2f} € · {self.get_status_display()}"


class ProAccount(models.Model):
    """Compte Miel Pro (wedding planners, organisateurs) : quota d'événements actifs en même temps, logo, accès clients.
    Pas encore de paiement en ligne : la demande reste « en attente » jusqu'à l'activation par un admin."""

    PLANS = [("pro5", "Pro 5"), ("pro12", "Pro 12")]
    BILLING = [("month", "Mensuel"), ("year", "Annuel (2 mois offerts)")]
    STATUS = [("pending", "En attente de paiement"), ("active", "Actif"), ("cancelled", "Arrêté")]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="miel_pro")
    company = models.CharField("Entreprise", max_length=120, blank=True)
    logo = models.ImageField(upload_to="pro/logos/", blank=True)
    plan = models.CharField(max_length=10, choices=PLANS, default="pro5")
    billing = models.CharField(max_length=10, choices=BILLING, default="month")
    status = models.CharField(max_length=10, choices=STATUS, default="pending")
    price_cents = models.PositiveIntegerField(default=0, help_text="Prix de la période demandée")
    certified_price = models.BooleanField(default=False, help_text="Prix partenaire certifié Miel Academy")
    active_until = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = "Compte Pro"
        verbose_name_plural = "Comptes Pro"

    def __str__(self):
        return f"{self.company or self.user.username} · {self.get_plan_display()} · {self.get_status_display()}"


class AcademyEnrollment(models.Model):
    """Inscription à Miel Academy (vendue à part : 79 €, ou 39 € pour les inscriptions avant la date limite)."""

    STATUS = [("pending", "En attente de paiement"), ("paid", "Payé")]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="miel_academy")
    price_cents = models.PositiveIntegerField()
    status = models.CharField(max_length=10, choices=STATUS, default="pending")
    created_at = models.DateTimeField(default=timezone.now)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Inscription Academy"

    def __str__(self):
        return f"{self.user.username} · {self.price_cents / 100:.0f} € · {self.get_status_display()}"


class ModuleProgress(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="miel_modules")
    module = models.CharField(max_length=30)
    read_at = models.DateTimeField(null=True, blank=True)
    exercise_at = models.DateTimeField(null=True, blank=True)
    attempts = models.PositiveSmallIntegerField(default=0)
    best_score = models.PositiveSmallIntegerField(default=0, help_text="Meilleur score au quiz, en %")
    passed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = [("user", "module")]
        verbose_name = "Progression Academy"


class Certificate(models.Model):
    """Certificat « Partenaire Miel certifié » : certification de l'outil Miel (pas un diplôme officiel), valable 2 ans."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="miel_certificates")
    number = models.CharField(max_length=20, unique=True)
    name = models.CharField("Nom sur le certificat", max_length=120)
    issued_at = models.DateField(default=timezone.localdate)
    expires_at = models.DateField()

    class Meta:
        ordering = ["-issued_at"]
        verbose_name = "Certificat"

    def __str__(self):
        return f"{self.number} · {self.name}"

    @property
    def valid(self):
        return self.expires_at >= timezone.localdate()
