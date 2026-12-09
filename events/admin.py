from django.contrib import admin

from events import models as m


@admin.register(m.Song)
class SongAdmin(admin.ModelAdmin):
    """Catalogue musical : seul le concepteur ajoute ou modifie les morceaux."""

    list_display = ("title", "artist", "active", "order", "youtube_url", "spotify_url")
    list_editable = ("active", "order")


class VenueInline(admin.TabularInline):
    model = m.Venue
    extra = 0


class CategoryInline(admin.TabularInline):
    model = m.Category
    extra = 0


@admin.register(m.Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("__str__", "type", "date", "owner", "offer", "trial_ends_at", "slug", "deleted_at")
    list_filter = ("type", "offer", ("deleted_at", admin.EmptyFieldListFilter))

    def get_queryset(self, request):  # corbeille comprise (colonne « deleted_at »)
        return m.Event.all_objects.all()
    search_fields = ("slug", "owner__username")
    inlines = [VenueInline, CategoryInline]


@admin.register(m.Guest)
class GuestAdmin(admin.ModelAdmin):
    list_display = ("full_name", "event", "attending", "category", "arrived")
    list_filter = ("attending", "arrived")
    search_fields = ("first_name", "last_name", "email")


for model in (m.Moment, m.Wish, m.AlerterItem, m.Role, m.Contact, m.Table, m.Gift, m.GiftReservation, m.AlertLog):
    admin.site.register(model)


# ---------------------------------------------------------------- aide de l'assistant
from django.urls import reverse  # noqa: E402
from django.utils.html import format_html  # noqa: E402
from urllib.parse import urlencode  # noqa: E402

from events.models import HelpEntry, UnansweredQuestion  # noqa: E402


@admin.register(HelpEntry)
class HelpEntryAdmin(admin.ModelAdmin):
    list_display = ("__str__", "category", "context", "hits", "useful", "active")
    list_filter = ("active", "category")
    search_fields = ("keywords", "question", "answer", "key")
    readonly_fields = ("hits", "helpful", "not_helpful", "updated_at")
    fieldsets = (
        (None, {"fields": ("question", "answer", "keywords", "actions", "active")}),
        ("Classement", {"fields": ("category", "context", "key")}),
        ("Statistiques", {"fields": ("hits", "helpful", "not_helpful", "updated_at")}),
    )

    @admin.display(description="👍 / 👎")
    def useful(self, obj):
        return f"{obj.helpful} / {obj.not_helpful}"

    def get_changeform_initial_data(self, request):
        """Pré-remplit la fiche depuis une question sans réponse (?from_question=<id>)."""
        initial = super().get_changeform_initial_data(request)
        qid = request.GET.get("from_question")
        if qid:
            q = UnansweredQuestion.objects.filter(pk=qid).first()
            if q:
                from events.services.help import tokens
                initial.update({"question": {q.lang: q.text}, "answer": {q.lang: ""}, "keywords": " ".join(sorted(set(tokens(q.text)))),
                                "context": q.context if q.context in ("panel", "tables", "gifts") or q.context.startswith("bot:") else ""})
        return initial

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        qid = request.GET.get("from_question")
        if qid and not change:
            UnansweredQuestion.objects.filter(pk=qid).update(resolved=obj)


@admin.register(UnansweredQuestion)
class UnansweredQuestionAdmin(admin.ModelAdmin):
    list_display = ("text", "count", "lang", "context", "last_at", "answer_link")
    list_filter = ("resolved", "lang")
    search_fields = ("text",)
    readonly_fields = ("normalized", "first_at", "last_at", "user", "event")
    actions = ["ask_ai", "mark_done"]

    @admin.action(description="🤖 Demander une proposition de réponse à l'IA")
    def ask_ai(self, request, queryset):
        from events.services import ai
        if not cfg("AI_API_KEY"):
            return self.message_user(request, "Aucune clé API : règle-la dans ⚙️ Configuration de Miel.", dj_messages.ERROR)
        n = sum(ai.save_suggestion(ai.suggest(q.text, q.lang), source_question=q) for q in queryset[:10])
        self.message_user(request, f"{n} proposition(s) prête(s) dans 💡 Propositions de l'IA." if n else
                          "L'IA n'a pas pu répondre (clé, réseau ou compte gratuit PythonAnywhere ?).", dj_messages.SUCCESS if n else dj_messages.WARNING)

    @admin.display(description="Réponse")
    def answer_link(self, obj):
        if obj.resolved_id:
            return format_html('<a href="{}">✅ {}</a>', reverse("admin:events_helpentry_change", args=[obj.resolved_id]), obj.resolved)
        return format_html('<a class="button" href="{}?{}">✍️ Créer la réponse</a>', reverse("admin:events_helpentry_add"), urlencode({"from_question": obj.pk}))

    @admin.action(description="Marquer comme traitées (sans créer de réponse)")
    def mark_done(self, request, queryset):
        from events.models import HelpEntry
        done, _ = HelpEntry.objects.get_or_create(key="traitee-sans-reponse", defaults={"question": {"fr": "(question traitée sans réponse)"}, "answer": {"fr": ""}, "active": False})
        queryset.update(resolved=done)


# En-tête de l'admin avec le numéro de version
from django.conf import settings as _settings  # noqa: E402

admin.site.site_header = "🍯 Miel — administration"
admin.site.site_title = "Miel admin"
admin.site.index_title = f"Tableau de bord · version {_settings.MIEL_VERSION}"


# --------------------------------------------------------------------------- Configuration de Miel
from django import forms  # noqa: E402
from django.contrib import messages as dj_messages  # noqa: E402
from django.shortcuts import redirect  # noqa: E402
from django.urls import path, reverse  # noqa: E402

import re  # noqa: E402

from events import crypto  # noqa: E402
from events.config import cfg, clear as clear_cfg  # noqa: E402


class SiteConfigForm(forms.ModelForm):
    """Les secrets ne sont jamais réaffichés : un champ vide garde l'ancienne valeur, « effacer » la retire."""

    def _secret():
        return forms.CharField(required=False, strip=True,
                               widget=forms.PasswordInput(render_value=False, attrs={"autocomplete": "new-password", "size": 50}))

    telegram_bot_token = _secret()
    telegram_webhook_secret = _secret()
    email_password = _secret()
    whatsapp_token = _secret()
    ai_api_key = _secret()
    telegram_bot_token__clear = forms.BooleanField(required=False)
    telegram_webhook_secret__clear = forms.BooleanField(required=False)
    email_password__clear = forms.BooleanField(required=False)
    whatsapp_token__clear = forms.BooleanField(required=False)
    ai_api_key__clear = forms.BooleanField(required=False)

    class Meta:
        model = m.SiteConfig
        exclude = ("updated_by",) + m.SiteConfig.SECRETS

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        inst = self.instance
        bad = inst.unreadable() if inst.pk else []
        for name in m.SiteConfig.SECRETS:
            if name not in self.fields:
                continue
            mf = m.SiteConfig._meta.get_field(name)
            current = inst.secret(name) if inst.pk else ""
            hint = ("⚠️ Illisible avec la clé actuelle : ressaisis-le." if name in bad
                    else f"Actuel : {crypto.mask(current)} — laisse vide pour le garder." if current
                    else "Vide : la valeur du .env est utilisée s'il y en a une.")
            self.fields[name].label = f"{mf.verbose_name}"
            self.fields[name].help_text = f"{hint} {mf.help_text}".strip()
            if name + "__clear" in self.fields:
                self.fields[name + "__clear"].label = f"Effacer : {str(mf.verbose_name).lower()}"

    def clean_telegram_bot_token(self):
        v = self.cleaned_data.get("telegram_bot_token", "")
        if v and not re.fullmatch(r"\d{6,12}:[A-Za-z0-9_-]{30,}", v):
            raise forms.ValidationError("Ce n'est pas un token de bot Telegram (format attendu : 123456789:AA…).")
        return v

    def clean_telegram_bot_username(self):
        return (self.cleaned_data.get("telegram_bot_username") or "").strip().lstrip("@")

    def clean_ai_api_key(self):
        v = self.cleaned_data.get("ai_api_key", "")
        if v and (len(v) < 20 or " " in v):
            raise forms.ValidationError("Cette clé API semble incomplète : copie-la en entier depuis la Console Claude.")
        return v

    def save(self, commit=True):
        obj = super().save(commit=False)
        for name in m.SiteConfig.SECRETS:
            if self.cleaned_data.get(name + "__clear"):
                obj.set_secret(name, "")
            elif self.cleaned_data.get(name):
                obj.set_secret(name, self.cleaned_data[name])
        if obj.telegram_bot_token and not obj.telegram_webhook_secret:  # secret du webhook créé tout seul
            import secrets as _s
            obj.set_secret("telegram_webhook_secret", _s.token_urlsafe(32))
        if commit:
            obj.save()
        return obj



@admin.register(m.SiteConfig)
class SiteConfigAdmin(admin.ModelAdmin):
    form = SiteConfigForm
    change_form_template = "admin/events/siteconfig/change_form.html"
    readonly_fields = ("updated_at", "updated_by")

    def get_fieldsets(self, request, obj=None):
        sec = lambda *names: [x for n in names for x in ((n, n + "__clear") if n in m.SiteConfig.SECRETS else (n,))]  # noqa: E731
        return [
            ("🌐 Site", {"fields": ["site_url"]}),
            ("✈️ Telegram", {"fields": sec("telegram_bot_token", "telegram_bot_username", "telegram_webhook_secret")}),
            ("📧 E-mails", {"fields": sec("email_host", "email_port", "email_use_tls", "email_user", "email_password", "default_from_email")}),
            ("💬 WhatsApp (préparé)", {"fields": sec("whatsapp_token", "whatsapp_phone_id"), "classes": ["collapse"]}),
            ("🤖 Assistant IA", {"fields": sec("ai_enabled", "ai_api_key", "ai_model", "ai_daily_limit")}),
            ("🎞 GIF", {"fields": ["giphy_api_key"]}),
            ("Historique", {"fields": ["updated_at", "updated_by"]}),
        ]

    # Réservé au superutilisateur, une seule page, jamais supprimée
    def has_module_permission(self, request):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        obj = m.SiteConfig.load()
        return redirect(reverse("admin:events_siteconfig_change", args=[obj.pk]))

    def save_model(self, request, obj, form, change):
        obj.updated_by = request.user
        super().save_model(request, obj, form, change)
        clear_cfg()

    def construct_change_message(self, request, form, formsets, add=False):
        # Historique : les noms des champs modifiés, jamais les valeurs
        changed = [f.replace("__clear", " (effacé)") for f in form.changed_data if form.cleaned_data.get(f) not in (None, "", False) or not f.endswith("__clear")]
        return [{"changed": {"fields": changed}}] if changed else []

    def change_view(self, request, object_id, form_url="", extra_context=None):
        from events.config import source
        obj = m.SiteConfig.load()
        ctx = {
            "key_source": crypto.key_source(),
            "unreadable": obj.unreadable(),
            "sources": [(n, source(n)) for n in ("TELEGRAM_BOT_TOKEN", "EMAIL_HOST", "EMAIL_HOST_PASSWORD", "AI_API_KEY", "GIPHY_API_KEY", "SITE_URL")],
        }
        ctx.update(extra_context or {})
        return super().change_view(request, object_id, form_url, ctx)

    def get_urls(self):
        return [path("tester/<str:what>/", self.admin_site.admin_view(self.run_test), name="events_siteconfig_test")] + super().get_urls()

    def run_test(self, request, what):
        if not request.user.is_superuser or request.method != "POST":
            return redirect("admin:index")
        from events.services import config_tests
        ok, msg = config_tests.run(what, request)
        (dj_messages.success if ok else dj_messages.error)(request, msg)
        return redirect(reverse("admin:events_siteconfig_change", args=[m.SiteConfig.load().pk]))


# --------------------------------------------------------------------------- IA : réponses et propositions
def _langs_table(d):
    rows = "".join(format_html("<tr><th style='padding:4px 10px;text-align:left'>{}</th><td style='padding:4px 10px'>{}</td></tr>", k, v)
                   for k, v in (d or {}).items())
    return format_html("<table>{}</table>", format_html(rows)) if rows else "—"


@admin.register(m.AIAnswer)
class AIAnswerAdmin(admin.ModelAdmin):
    list_display = ("question", "found", "useful", "lang", "entry", "created_at")
    list_filter = ("found", "useful", "lang")
    search_fields = ("question", "answer")
    readonly_fields = [f.name for f in m.AIAnswer._meta.fields]
    actions = ["ask_ai"]

    def has_add_permission(self, request):
        return False

    @admin.action(description="🤖 Proposer une meilleure réponse (pour les 👎)")
    def ask_ai(self, request, queryset):
        from events.services import ai
        n = sum(ai.save_suggestion(ai.suggest(a.question, a.lang, target=a.entry, bad_answer=a.answer), source_answer=a) for a in queryset[:10])
        self.message_user(request, f"{n} proposition(s) prête(s) dans 💡 Propositions de l'IA.")


@admin.register(m.HelpSuggestion)
class HelpSuggestionAdmin(admin.ModelAdmin):
    list_display = ("__str__", "kind", "status", "target", "created_at")
    list_filter = ("status", "kind")
    readonly_fields = ("kind", "target", "source_question", "source_answer", "reason", "questions", "answers", "keywords",
                       "created_at", "decided_at", "decided_by")
    fields = ("status", "kind", "target", "reason", "questions", "answers", "keywords", "payload", "source_question", "source_answer",
              "created_at", "decided_at", "decided_by")
    actions = ["approve", "reject"]

    def has_add_permission(self, request):
        return False

    @admin.display(description="Question (toutes langues)")
    def questions(self, obj):
        return _langs_table((obj.payload or {}).get("question"))

    @admin.display(description="Réponse (toutes langues)")
    def answers(self, obj):
        return _langs_table((obj.payload or {}).get("answer"))

    @admin.display(description="Mots-clés")
    def keywords(self, obj):
        return (obj.payload or {}).get("keywords", "")

    @admin.action(description="✅ Publier dans la base")
    def approve(self, request, queryset):
        from events.services import ai
        n = 0
        for s in queryset.filter(status="pending"):
            ai.publish(s, request.user)
            n += 1
        self.message_user(request, f"{n} réponse(s) publiée(s) : Miel les utilise dès maintenant.")

    @admin.action(description="❌ Rejeter")
    def reject(self, request, queryset):
        from django.utils import timezone
        queryset.filter(status="pending").update(status="rejected", decided_by=request.user, decided_at=timezone.now())

    def save_model(self, request, obj, form, change):
        """Passer le statut à « Publiée » dans le formulaire publie aussi la réponse (après tes corrections du JSON)."""
        from events.services import ai
        if obj.status == "approved" and change and m.HelpSuggestion.objects.get(pk=obj.pk).status != "approved":
            obj.status = "pending"
            super().save_model(request, obj, form, change)
            ai.publish(obj, request.user)
            return
        super().save_model(request, obj, form, change)



# ---------------------------------------------------------------- planificateur intégré
from django.utils import timezone as _tz  # noqa: E402


@admin.register(m.ScheduledJob)
class ScheduledJobAdmin(admin.ModelAdmin):
    list_display = ("label", "schedule", "enabled", "status", "last_run", "next_run", "last_result", "runs")
    list_editable = ("enabled",)
    fields = ("label", "schedule", "enabled", "last_run", "last_ok", "last_result", "last_duration", "next_run", "runs")
    readonly_fields = ("label", "schedule", "last_run", "last_ok", "last_result", "last_duration", "next_run", "runs")
    actions = ["run_now"]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.display(description="Tâche")
    def label(self, o):
        from events.scheduler import JOBS
        j = JOBS.get(o.name)
        return j.label if j else f"{o.name} (n'existe plus)"

    @admin.display(description="Fréquence")
    def schedule(self, o):
        from events.scheduler import JOBS
        j = JOBS.get(o.name)
        return j.schedule_text() if j else "—"

    @admin.display(description="État")
    def status(self, o):
        if o.running_since:
            return "⏳ en cours"
        if o.last_ok is None:
            return "—"
        return "✅" if o.last_ok else "❌ erreur"

    @admin.action(description="▶ Lancer maintenant")
    def run_now(self, request, queryset):
        from events import scheduler
        for o in queryset:
            if o.name not in scheduler.JOBS:
                continue
            ran, result = scheduler.run_job(o.name, force=True)
            level = dj_messages.SUCCESS if ran else dj_messages.WARNING
            dj_messages.add_message(request, level, f"{scheduler.JOBS[o.name].label} : {result if ran else 'déjà en cours'}")

    def changelist_view(self, request, extra_context=None):
        from events import scheduler
        scheduler.sync()
        mode = ("les visites du site les déclenchent (au plus une vérification par minute), "
                "ou la commande « run_scheduler » si elle tourne" if _settings.SCHEDULER_ON_REQUEST
                else "seule la commande « run_scheduler » (ou « run_tasks ») les déclenche : SCHEDULER_ON_REQUEST=0")
        dj_messages.info(request, f"Les tâches se lancent toutes seules : {mode}. Heure du serveur : {_tz.localtime():%d/%m/%Y %H:%M}.")
        return super().changelist_view(request, extra_context)


@admin.register(m.Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("created_at", "user", "event", "title", "read_at")
    list_filter = ("read_at",)
    search_fields = ("title", "text", "user__username")
    raw_id_fields = ("user", "event")


@admin.register(m.Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    """Achats (forfaits et petits plus). Sans paiement en ligne : vérifie le paiement reçu, puis « Marquer payé »."""

    list_display = ("created_at", "event", "user", "label", "prix", "status", "paid_at")
    list_filter = ("status", "kind")
    search_fields = ("event__slug", "user__username", "label")
    readonly_fields = ("event", "user", "kind", "label", "amount_cents", "discount", "currency", "created_at", "paid_at")
    actions = ["marquer_paye", "annuler"]

    @admin.display(description="Prix")
    def prix(self, obj):
        return f"{obj.amount_cents / 100:.2f} €"

    @admin.action(description="✅ Marquer payé (active l'achat sur l'événement)")
    def marquer_paye(self, request, queryset):
        from events.services import offers
        n = 0
        for p in queryset.filter(status="pending"):
            offers.mark_paid(p)
            n += 1
        self.message_user(request, f"{n} achat(s) activé(s).")

    @admin.action(description="Annuler")
    def annuler(self, request, queryset):
        n = queryset.filter(status="pending").update(status="cancelled")
        self.message_user(request, f"{n} achat(s) annulé(s).")


@admin.register(m.ProAccount)
class ProAccountAdmin(admin.ModelAdmin):
    """Comptes Pro. Sans paiement en ligne : vérifie le paiement reçu, puis « Activer / prolonger »."""

    list_display = ("user", "company", "plan", "billing", "prix", "certified_price", "status", "active_until", "evenements_actifs")
    list_filter = ("status", "plan", "billing", "certified_price")
    search_fields = ("user__username", "user__email", "company")
    actions = ["activer", "arreter"]

    @admin.display(description="Prix de la période")
    def prix(self, obj):
        return f"{obj.price_cents / 100:.2f} €"

    @admin.display(description="Événements actifs")
    def evenements_actifs(self, obj):
        from events.services import pro
        return f"{pro.active_events(obj.user).count()} / {pro.quota(obj)}"

    @admin.action(description="✅ Activer / prolonger (paiement reçu)")
    def activer(self, request, queryset):
        from events.services import pro
        for acc in queryset:
            pro.activate(acc)
        self.message_user(request, f"{queryset.count()} compte(s) Pro activé(s).")

    @admin.action(description="Arrêter")
    def arreter(self, request, queryset):
        self.message_user(request, f"{queryset.update(status='cancelled')} compte(s) arrêté(s).")


@admin.register(m.AcademyEnrollment)
class AcademyEnrollmentAdmin(admin.ModelAdmin):
    list_display = ("user", "prix", "status", "created_at", "paid_at", "modules_reussis", "certifie")
    list_filter = ("status",)
    search_fields = ("user__username", "user__email")
    actions = ["marquer_paye"]

    @admin.display(description="Prix")
    def prix(self, obj):
        return f"{obj.price_cents / 100:.0f} €"

    @admin.display(description="Modules réussis")
    def modules_reussis(self, obj):
        from events.academy_content import MODULES
        return f"{m.ModuleProgress.objects.filter(user=obj.user, passed_at__isnull=False).count()} / {len(MODULES)}"

    @admin.display(description="Certifié", boolean=True)
    def certifie(self, obj):
        from events.services import pro
        return pro.certificate(obj.user) is not None

    @admin.action(description="✅ Marquer payé (ouvre les modules)")
    def marquer_paye(self, request, queryset):
        from events.services import pro
        n = 0
        for e in queryset.filter(status="pending"):
            pro.mark_enrollment_paid(e)
            n += 1
        self.message_user(request, f"{n} inscription(s) activée(s).")


@admin.register(m.ModuleProgress)
class ModuleProgressAdmin(admin.ModelAdmin):
    list_display = ("user", "module", "read_at", "exercise_at", "attempts", "best_score", "passed_at")
    list_filter = ("module",)
    search_fields = ("user__username",)


@admin.register(m.Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ("number", "name", "user", "issued_at", "expires_at", "valid")
    search_fields = ("number", "name", "user__username")

    @admin.display(description="Valable", boolean=True)
    def valid(self, obj):
        return obj.valid
