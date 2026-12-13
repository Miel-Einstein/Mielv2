"""Pages HTML (organisateur et invités)."""
from django.contrib.auth import login
from django.contrib.auth import views as auth_views
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from datetime import timedelta

from django.utils import timezone, translation
from django.views.decorators.http import require_POST

from events import serializers as S
from django.contrib import messages

from events.models import TRASH_DAYS, EventType, Event, Reaction, TermsAcceptance, UserSettings
from events.languages import dj
from events.ui_i18n import COOKIE as UI_COOKIE, UI_LANGS, ui_lang_for
from events.services import pdf, seating
from events.services import plan_svg as plan_render
from events.services.defaults import seed_event_defaults
from events.themes import theme_of

LANG_COOKIE = "miel_lang"


# ---------------------------------------------------------------- comptes
class MielLoginForm(AuthenticationForm):
    """Comme la connexion standard, mais explique quand le compte attend encore l'activation par e-mail."""

    def clean(self):
        try:
            return super().clean()
        except ValidationError:
            u = User.objects.filter(username=self.cleaned_data.get("username"), is_active=False).first()
            if u and u.check_password(self.cleaned_data.get("password") or ""):
                self.inactive_user = u
                raise ValidationError("inactive", code="inactive")
            raise


class MielLoginView(auth_views.LoginView):
    form_class = MielLoginForm

    def form_invalid(self, form):
        u = getattr(form, "inactive_user", None)
        if u:
            self.request.session["pending_uid"] = u.pk
        return super().form_invalid(form)


class PasswordReset(auth_views.PasswordResetView):
    """Mot de passe oublié : l'e-mail part dans la langue d'interface choisie sur la page."""
    email_template_name = "registration/password_reset_email.txt"
    subject_template_name = "registration/password_reset_subject.txt"

    def form_valid(self, form):
        self.extra_email_context = {"ui_lang": ui_lang_for(self.request)}
        return super().form_valid(form)


def signup(request):
    """Inscription : les conditions d'utilisation doivent être acceptées (pop-up)."""
    errors, data = [], {}
    if request.method == "POST":
        data = {"username": request.POST.get("username", "").strip(), "email": request.POST.get("email", "").strip()}
        password, confirmation = request.POST.get("password", ""), request.POST.get("confirmation", "")
        if not all([data["username"], data["email"], password, confirmation]):
            errors.append("Merci de remplir tous les champs")
        if password != confirmation:
            errors.append("Attention : les deux mots de passe doivent être identiques")
        try:
            validate_email(data["email"])
        except ValidationError:
            errors.append("Merci d'entrer une adresse e-mail valide")
        if data["username"] and User.objects.filter(username__iexact=data["username"]).exists():
            errors.append("Ce nom d'utilisateur existe déjà")
        if data["email"] and User.objects.filter(email__iexact=data["email"]).exists():
            errors.append("Un compte existe déjà avec cet e-mail")
        if request.POST.get("terms_accepted") != "1":
            errors.append("Vous devez accepter les conditions d'utilisation pour vous inscrire sur Miel.")
        if not errors:
            try:
                validate_password(password, User(username=data["username"], email=data["email"]))
            except ValidationError as e:
                errors += list(e.messages)
        if not errors:
            from events.services import verify
            need = verify.required()
            user = User.objects.create_user(data["username"], data["email"], password, is_active=not need)
            TermsAcceptance.objects.create(user=user)
            lang = ui_lang_for(request)
            UserSettings.objects.update_or_create(user=user, defaults={"ui_lang": lang})
            if need:  # compte inactif tant que l'adresse n'est pas confirmée
                try:
                    verify.send(user, lang, request)
                except Exception as exc:  # e-mail impossible : on n'empêche pas l'inscription
                    import logging
                    logging.getLogger(__name__).warning("E-mail d'activation non envoyé : %s", exc)
                    user.is_active = True
                    user.save(update_fields=["is_active"])
                    login(request, user)
                    return redirect("home")
                request.session["pending_uid"] = user.pk
                return redirect("verify_sent")
            login(request, user)
            return redirect("home")
    from events.services.ai import enabled as ai_enabled
    return render(request, "registration/signup.html", {"errors": errors, "data": data, "ai_enabled": ai_enabled()})


# ---------------------------------------------------------------- validation de l'e-mail
def _mask_email(email):
    name, _, domain = (email or "").partition("@")
    return (name[:2] + "•" * max(1, len(name) - 2) + "@" + domain) if domain else ""


def verify_sent(request):
    user = User.objects.filter(pk=request.session.get("pending_uid"), is_active=False).first()
    return render(request, "registration/verify_sent.html", {"pending": user, "masked": _mask_email(user.email) if user else ""})


@require_POST
def verify_resend(request):
    from events.services import verify
    user = User.objects.filter(pk=request.session.get("pending_uid"), is_active=False).first()
    typed = request.POST.get("email", "").strip()
    if not user and typed:
        user = User.objects.filter(email__iexact=typed, is_active=False).first()
        if user:
            request.session["pending_uid"] = user.pk
    if user:
        ok, why = verify.can_send(user)
        if ok:
            lang = getattr(getattr(user, "miel_settings", None), "ui_lang", None) or ui_lang_for(request)
            try:
                verify.send(user, lang, request)
                messages.success(request, "Nouvel e-mail envoyé. L'ancien lien ne fonctionne plus.")
            except Exception:
                messages.error(request, "L'e-mail n'a pas pu partir. Réessaie dans quelques minutes.")
        elif why == "minute":
            messages.error(request, "Attends une minute avant de demander un nouvel e-mail.")
        else:
            messages.error(request, "Trop d'e-mails envoyés aujourd'hui. Réessaie demain.")
    elif typed:  # même réponse qu'il existe un compte ou non
        messages.success(request, "Si un compte en attente existe pour cette adresse, un nouvel e-mail est parti.")
    return redirect("verify_sent")


def activate(request, token):
    """GET : page avec un bouton (les antivirus de messagerie qui ouvrent les liens ne l'activent pas). POST : activation."""
    from events.services import verify
    if request.method == "POST":
        state, user = verify.activate(token)
        if state == "ok":
            login(request, user, backend="django.contrib.auth.backends.ModelBackend")
            request.session.pop("pending_uid", None)
            messages.success(request, "Ton compte est activé. Bienvenue sur Miel ! 🐝")
            return redirect("home")
    else:
        state, user = verify.check(token)
    if user and state in ("expired", "replaced"):
        request.session["pending_uid"] = user.pk
    return render(request, "registration/activate.html", {"state": state, "token": token})


# ---------------------------------------------------------------- organisateur
from events.services import offers  # noqa: E402


def _screen_live(event):
    """Direct de l'écran géant : son coupé, lecture auto, sans le plein écran du lecteur (le nôtre garde les vœux par-dessus)."""
    from events.services.live import live_embed
    u = live_embed(event.live_url, autoplay=True, muted=True)
    return u + "&fs=0" if u and "youtube-nocookie.com" in u else u


def offer_locked(request, event, feature, is_owner=True):
    """Fonction premium pas encore incluse dans l'offre : page claire, avec le chemin pour la débloquer."""
    return render(request, "events/locked.html", {"event": event, "feature": offers.FEATURES[feature], "is_owner": is_owner,
                                                  "pitch": offers.pitch(event, lang=ui_lang_for(request))}, status=402)


def owned(request, slug):
    event = get_object_or_404(Event, slug=slug)
    if event.owner_id != request.user.id and not request.user.is_superuser:
        raise Http404
    return event


@login_required
def home(request):
    from events.services import trash as trash_svc
    trashed = Event.all_objects.filter(owner=request.user, deleted_at__isnull=False).order_by("-deleted_at")
    for e in trashed:
        e.days_left = trash_svc.days_left(e)
    return render(request, "events/home.html", {"events": request.user.events.all(), "types": EventType.choices,
                                                "trashed": trashed, "trash_days": TRASH_DAYS})


def _owned_any(request, slug):
    """Comme owned(), mais trouve aussi les événements dans la corbeille."""
    event = get_object_or_404(Event.all_objects, slug=slug)
    if event.owner_id != request.user.id and not request.user.is_superuser:
        raise Http404
    return event


@login_required
@require_POST
def event_delete(request, slug):
    from events.services import trash as trash_svc
    event = owned(request, slug)
    typed = " ".join(request.POST.get("confirm", "").split()).casefold()
    names = {" ".join(str(v).split()).casefold() for v in (event.title or {}).values() if v}
    if typed not in names:
        messages.error(request, "Le nom tapé ne correspond pas : l'événement n'a pas été supprimé.")
        return redirect("home")
    trash_svc.trash(event)
    messages.success(request, f"« {event} » est dans la corbeille. Tu peux le restaurer pendant {TRASH_DAYS} jours.")
    return redirect("home")


@login_required
@require_POST
def event_restore(request, slug):
    from events.services import trash as trash_svc
    event = _owned_any(request, slug)
    trash_svc.restore(event)
    messages.success(request, f"« {event} » est restauré.")
    return redirect("home")


@login_required
@require_POST
def event_purge(request, slug):
    from events.services import trash as trash_svc
    event = _owned_any(request, slug)
    if not event.deleted_at:  # on ne supprime définitivement que depuis la corbeille
        raise Http404
    name = str(event)
    trash_svc.purge(event)
    messages.success(request, f"« {name} » est supprimé définitivement.")
    return redirect("home")


@login_required
def event_export(request, slug):
    from events.services import trash as trash_svc
    event = _owned_any(request, slug)
    resp = HttpResponse(trash_svc.export_zip(event), content_type="application/zip")
    resp["Content-Disposition"] = f'attachment; filename="miel-{event.slug}.zip"'
    return resp


@login_required
@require_POST
def event_create(request):
    # Double clic ou page renvoyée : on reprend l'événement vide créé il y a moins d'une minute
    recent = request.user.events.filter(created_at__gte=timezone.now() - timedelta(minutes=1), title__fr="Mon événement").first()
    if recent:
        return redirect("bot", slug=recent.slug)
    etype = request.POST.get("type") if request.POST.get("type") in EventType.values else EventType.MARIAGE
    title = (request.POST.get("title") or "").strip() or "Mon événement"
    services = ["carte", "cadeaux", "tables", "alerter", "mur", "moments"] + (["site"] if etype == "mariage" else [])
    from events.services import pro as pro_svc
    offer = "pro" if pro_svc.room_left(request.user) > 0 else "essai"
    event = Event.objects.create(owner=request.user, type=etype, title={"fr": title}, subtitle={"fr": ""}, offer=offer,
                                 languages=["fr"], services=services, kids_table=etype in ("mariage", "bapteme"))
    seed_event_defaults(event)
    return redirect("bot", slug=event.slug)


def _organizer_ctx(event, page):
    return {"event": event, "event_json": S.event_data(event), "page": page}


@login_required
def bot(request, slug):
    """L'assistant est un pop-up disponible sur toutes les pages : on ouvre le panneau avec le pop-up."""
    owned(request, slug)
    return redirect(reverse("panel", kwargs={"slug": slug}) + "?bot=1")


@login_required
def panel(request, slug):
    return render(request, "events/panel.html", _organizer_ctx(owned(request, slug), "panel"))


@login_required
def tables_page(request, slug):
    return render(request, "events/tables.html", _organizer_ctx(owned(request, slug), "tables"))


@login_required
def gifts_manager(request, slug):
    return render(request, "events/gifts_manager.html", _organizer_ctx(owned(request, slug), "gifts"))


def _plan_opts(request, event):
    lang = request.GET.get("lang") if request.GET.get("lang") in (event.languages or ["fr"]) else (event.languages or ["fr"])[0]
    style = request.GET.get("style") if request.GET.get("style") in plan_render.STYLES else "jardin"
    layout = request.GET.get("layout") if request.GET.get("layout") in plan_render.LAYOUTS else "cards"
    return {"style": style, "lang": lang, "photo": request.GET.get("photo", "1") == "1", "quotes": request.GET.get("quotes", "1") == "1",
            "layout": layout, "sort": "nom" if request.GET.get("sort") == "nom" else "prenom"}


@login_required
def plan_pdf(request, slug):
    """Plan de table en PDF A4 (plusieurs pages, une table n'est jamais coupée)."""
    event = owned(request, slug)
    if not offers.allows(event, "print"):
        return offer_locked(request, event, "print")
    o = _plan_opts(request, event)
    buf = plan_render.render_pdf(event, **o)
    return FileResponse(buf, as_attachment=request.GET.get("inline") != "1", filename=f"plan-de-table-{event.slug}-{o['layout']}-{o['style']}.pdf")


@login_required
def plan_svg(request, slug):
    """Plan de table en SVG : une grande affiche, nette à toutes les tailles (impression, écran, imprimeur)."""
    event = owned(request, slug)
    if not offers.allows(event, "print"):
        return offer_locked(request, event, "print")
    o = _plan_opts(request, event)
    resp = HttpResponse(plan_render.render_svg(event, **o), content_type="image/svg+xml; charset=utf-8")
    if request.GET.get("inline") != "1":
        resp["Content-Disposition"] = f'attachment; filename="plan-de-table-{event.slug}-{o["layout"]}-{o["style"]}.svg"'
    return resp


# ---------------------------------------------------------------- invités
def pick_lang(request, event):
    langs = event.languages or ["fr"]
    lang = request.GET.get("lang") or request.COOKIES.get(LANG_COOKIE) or translation.get_language_from_request(request)
    lang = (lang or "")[:2]
    if lang not in langs:
        lang = langs[0]
    translation.activate(dj(lang))
    request.LANGUAGE_CODE = lang
    return lang


BG_PAGES_SITE = {"events/site_A.html", "events/site_B.html", "events/site_C.html"}
BG_PAGES_ALL = BG_PAGES_SITE | {"events/rsvp.html", "events/wall.html", "events/gift_list.html", "events/map.html"}


def site_bg_css(event, template):
    """CSS du fond choisi par l'organisateur (couleur, dégradé ou photo, avec un voile pour la lisibilité)."""
    bg = event.site_bg or {}
    mode = bg.get("mode", "default")
    pages = BG_PAGES_ALL if bg.get("scope") == "all" else BG_PAGES_SITE
    if mode == "default" or template not in pages:
        return ""
    c1, c2 = bg.get("c1", "#faf6ef"), bg.get("c2", "#e7d4ad")
    a = max(0, min(85, int(bg.get("veil", 0)))) / 100
    v = f"rgba(255,255,255,{a})" if bg.get("tone") != "dark" else f"rgba(0,0,0,{a})"
    veil = f"linear-gradient({v},{v})"
    if mode == "color":
        layers = f"{veil},{c1}"
    elif mode == "gradient":
        layers = f"{veil},linear-gradient(160deg,{c1},{c2})"
    elif mode == "image" and event.site_bg_image:
        url = event.site_bg_image.url.replace('"', "%22").replace("\\", "")
        layers = f'{veil},url("{url}") center/cover no-repeat,{c1}'
    else:
        return ""
    return (f"html{{background:{c1}}}body.guest-body{{background:transparent!important}}"
            f"body.guest-body::after{{content:'';position:fixed;inset:0;z-index:-1;pointer-events:none;background:{layers}}}")


def guest_render(request, template, event, ctx=None):
    lang = pick_lang(request, event)
    context = {"event": event, "lang": lang, "langs": event.languages,
               "song": S.song_data(event.song), "public": {"slug": event.slug, "lang": lang,
               "start_ms": S.event_data(event)["start_ms"], "title": event.title_in(lang)}}
    from events.services.live import live_embed
    context["live_embed"] = live_embed(event.live_url)
    from events.services import pro as pro_svc
    context["pro_brand"] = pro_svc.brand(event)
    context.update(ctx or {})
    context["site_bg_css"] = site_bg_css(event, template)
    context["page_theme"] = theme_of(event.owner)
    resp = render(request, template, context)
    resp.set_cookie(LANG_COOKIE, lang, max_age=60 * 60 * 24 * 365, samesite="Lax")
    return resp


def share_link(request, token):
    event = get_object_or_404(Event, share_token=token)
    return redirect("event_home", slug=event.slug)


def event_home(request, slug):
    event = get_object_or_404(Event, slug=slug)
    if not event.site_enabled:
        return redirect("rsvp", slug=slug)
    choice = request.GET.get("tpl") if request.GET.get("tpl") in ("A", "B", "C") else event.site_template  # ?tpl= : aperçu
    tpl = {"A": "events/site_A.html", "B": "events/site_B.html", "C": "events/site_C.html"}.get(choice, "events/site_A.html")
    return guest_render(request, tpl, event, {"venues": event.venues.all(), "story": event.story.all(), "gallery": event.gallery.all()})


def rsvp(request, slug):
    event = get_object_or_404(Event, slug=slug)
    cats = event.categories.filter(is_honor=False)
    return guest_render(request, "events/rsvp.html", event, {
        "categories": cats, "venues": event.venues.all(),
        "rsvp_conf": {"kids_invited": event.kids_invited, "kids_table": event.kids_table, "age_with_parents": event.age_with_parents,
                      "age_kids_max": event.age_kids_max, "baby_chair": event.baby_chair, "ask_languages": event.ask_languages,
                      "conversation_languages": event.conversation_languages or event.languages, "max_companions": event.max_companions,
                      "access_needs": event.access_needs or []}})


def card(request, slug, token):
    event = get_object_or_404(Event, slug=slug)
    guest = get_object_or_404(event.guests, token=token)
    title = event.title_in(event.languages[0])
    monogram = " & ".join(w[0] for w in title.replace("&", " ").split()[:2]) if title else ""
    return guest_render(request, "events/card.html", event, {
        "guest": guest, "venues": event.venues.all(), "monogram": monogram,
        "wall_url": event.public_url("wall") + f"?g={guest.token}"})


@login_required
def card_preview(request, slug):
    """Aperçu de la carte pour l'assistant (invité fictif « Marie Dupont »)."""
    event = owned(request, slug)
    lang = request.GET.get("lang") if request.GET.get("lang") in event.languages else event.languages[0]
    title = event.title_in(lang)
    sample = type("Sample", (), {"first_name": "Marie", "full_name": "Marie Dupont"})()
    with translation.override(dj(lang)):
        return render(request, "events/partials/card.html", {
            "event": event, "lang": lang, "guest": sample, "venues": event.venues.all(), "song": S.song_data(event.song),
            "monogram": " & ".join(w[0] for w in title.replace("&", " ").split()[:2]) if title else "",
            "wall_url": event.public_url("wall")})


def card_pdf(request, slug, token):
    event = get_object_or_404(Event, slug=slug)
    guest = get_object_or_404(event.guests, token=token)
    lang = pick_lang(request, event)
    return FileResponse(pdf.card_pdf(event, guest, lang), as_attachment=True, filename=f"invitation-{guest.first_name.lower()}.pdf")


def wall(request, slug):
    event = get_object_or_404(Event, slug=slug)
    if not event.has("mur"):
        raise Http404
    done = [m for m in event.moments.filter(status="launched")]
    channels = list(event.telegram_channels.filter(active=True))
    from events.config import cfg
    return guest_render(request, "events/wall.html", event, {"emojis": Reaction.EMOJIS, "done_moments": done, "tg_channels": channels,
                                                             "giphy_key": cfg("GIPHY_API_KEY") or ""})


def screen(request, slug):
    event = get_object_or_404(Event, slug=slug)
    is_owner = request.user.is_authenticated and (request.user.id == event.owner_id or request.user.is_superuser)
    from events.services.live import live_embed
    if not offers.allows(event, "ecran"):
        return offer_locked(request, event, "ecran", is_owner)
    return guest_render(request, "events/screen.html", event, {"next_moment": event.moments.filter(status="ready").first(), "is_owner": is_owner,
                                                               "live_screen": _screen_live(event)})


def map_page(request, slug):
    event = get_object_or_404(Event, slug=slug)
    return guest_render(request, "events/map.html", event, {"venues_json": [S.venue_data(v) for v in event.venues.all()]})


def gift_list(request, slug):
    event = get_object_or_404(Event, slug=slug)
    if not event.has("cadeaux"):
        raise Http404
    return guest_render(request, "events/gift_list.html", event)


@login_required
def qr_download(request, slug, target, fmt):
    """QR code du mur ou de l'invitation : image PNG (toujours), ou PDF affiche + cartes de table (fichiers à imprimer)."""
    from django.urls import reverse
    from events.services import qr_print
    event = owned(request, slug)
    if target not in qr_print.TARGETS:
        raise Http404
    url = request.build_absolute_uri(reverse(qr_print.TARGETS[target]["route"], args=[event.slug]))
    name = f"qr-{qr_print.TARGETS[target]['file']}-{event.slug}"
    if fmt == "png":
        return FileResponse(qr_print.qr_png(url), as_attachment=True, filename=name + ".png", content_type="image/png")
    if not offers.allows(event, "print"):
        return offer_locked(request, event, "print")
    return FileResponse(qr_print.qr_pdf(event, target, url), as_attachment=False, filename=name + ".pdf", content_type="application/pdf")
