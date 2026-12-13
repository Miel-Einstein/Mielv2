"""Pages Miel Pro (tableau de bord multi-événements, logo, accès clients) et Miel Academy (modules, quiz, certificat)."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from events.academy_content import BY_KEY, MODULES, PASS_SCORE, by_key_for, modules_for
from events.ui_i18n import ui_lang_for
from events.models import Certificate, Event
from events.services import offers, pro

LOGO_MAX = 2 * 1024 * 1024


def _event_row(e):
    st = {"event": e, "offer": offers.PLANS.get(e.offer, offers.PLANS["essai"])["name"], "read_only": offers.read_only(e),
          "used": offers.people_used(e), "limit": offers.people_limit(e), "client": e.client_token}
    if offers.is_trial(e) and e.trial_ends_at:
        st["days_left"] = max(0, (e.trial_ends_at - timezone.now()).days)
    return st


@login_required
def pro_home(request):
    acc = pro.account(request.user)
    cert = pro.certificate(request.user)
    plans = []
    for k, p in pro.PRO_PLANS.items():
        month = p["certified" if cert else "standard"]
        plans.append({"key": k, "name": p["name"], "quota": p["quota"], "month": month / 100, "year": month * 10 / 100,
                      "certified": p["certified"] / 100, "standard": p["standard"] / 100})
    events = [_event_row(e) for e in request.user.events.all().order_by("date")]
    return render(request, "pro/home.html", {
        "acc": acc, "active": pro.is_active(acc), "cert": cert, "plans": plans, "events": events,
        "quota": pro.quota(acc), "used": pro.active_events(request.user).count(), "room": pro.room_left(request.user),
        "academy_price": pro.academy_price() / 100, "academy_early": pro.ACADEMY_EARLY_UNTIL, "demo": offers.demo_payments(), "page": "pro"})


@login_required
@require_POST
def pro_request(request):
    try:
        acc = pro.request_pro(request.user, request.POST.get("plan"), request.POST.get("billing"), request.POST.get("company", "").strip())
    except ValueError as e:
        messages.error(request, str(e))
        return redirect("pro_home")
    if acc.status == "active":
        messages.success(request, f"Miel {acc.get_plan_display()} est actif jusqu'au {acc.active_until:%d/%m/%Y}.")
    else:
        messages.success(request, "Demande enregistrée. Le paiement en ligne arrive bientôt : l'équipe Miel te contacte, "
                                  "et ton compte Pro s'active dès que le paiement est confirmé.")
    return redirect("pro_home")


@login_required
@require_POST
def pro_brand(request):
    from events.models import ProAccount
    acc, _ = ProAccount.objects.get_or_create(user=request.user)
    acc.company = request.POST.get("company", "").strip()[:120]
    f = request.FILES.get("logo")
    if f:
        if f.size > LOGO_MAX or not (f.content_type or "").startswith("image/"):
            messages.error(request, "Logo : une image de 2 Mo maximum.")
            return redirect("pro_home")
        acc.logo = f
    if request.POST.get("remove_logo"):
        acc.logo = ""
    acc.save()
    messages.success(request, "Ta marque est enregistrée : elle apparaît sur les pages invités de tes événements Pro.")
    return redirect("pro_home")


@login_required
@require_POST
def pro_attach(request, slug):
    event = get_object_or_404(Event, slug=slug, owner=request.user)
    try:
        pro.attach(request.user, event)
        messages.success(request, "Événement rattaché à ton compte Pro : toutes les fonctions sont ouvertes.")
    except ValueError as e:
        messages.error(request, str(e))
    return redirect("pro_home")


@login_required
@require_POST
def pro_client(request, slug):
    event = get_object_or_404(Event, slug=slug, owner=request.user)
    if request.POST.get("reset"):
        event.client_token = ""
    pro.client_link(event)
    messages.success(request, "Lien d'accès client prêt : copie-le et envoie-le à ton client.")
    return redirect("pro_home")


def client_view(request, token):
    """Suivi de l'événement pour le client d'un pro : sans compte, en lecture seule."""
    if not token or len(token) < 10:
        raise Http404
    event = get_object_or_404(Event, client_token=token)
    att = event.guests.filter(attending=True)
    tasks = event.alerter_items.filter(active=True).order_by("done", "id") if hasattr(event, "alerter_items") else []
    return render(request, "pro/client.html", {
        "event": event, "row": _event_row(event), "responses": event.guests.count(), "confirmed": offers.people_used(event),
        "declined": event.guests.filter(attending=False).count(), "arrived": att.filter(arrived=True).count(),
        "tasks": tasks, "brand": pro.brand(event)})


# ------------------------------------------------------------------ Academy
def _localized_progress(request):
    """Progression, avec les titres des modules dans la langue de l'interface."""
    mods = by_key_for(ui_lang_for(request))
    return [{**p, "module": mods.get(p["module"]["key"], p["module"])} for p in pro.progress(request.user)]


@login_required
def academy_home(request):
    return render(request, "pro/academy.html", {
        "enr": pro.enrollment(request.user), "access": pro.has_access(request.user), "progress": _localized_progress(request),
        "cert": pro.certificate(request.user), "price": pro.academy_price() / 100, "full_price": pro.ACADEMY_PRICE / 100,
        "early": pro.ACADEMY_EARLY_UNTIL, "is_early": timezone.localdate() <= pro.ACADEMY_EARLY_UNTIL,
        "pass_score": PASS_SCORE, "done": sum(1 for p in pro.progress(request.user) if p["passed"]), "total": len(MODULES), "page": "academy"})


@login_required
@require_POST
def academy_enroll(request):
    e = pro.enroll(request.user)
    if e.status == "paid":
        messages.success(request, "Bienvenue dans Miel Academy : les 6 modules sont ouverts.")
    else:
        messages.success(request, f"Inscription enregistrée ({e.price_cents / 100:.0f} €). Le paiement en ligne arrive bientôt : "
                                  "l'équipe Miel te contacte, et les modules s'ouvrent dès que le paiement est confirmé.")
    return redirect("academy_home")


@login_required
def academy_module(request, key):
    if key not in BY_KEY:
        raise Http404
    mods = modules_for(ui_lang_for(request))  # contenu dans la langue de l'interface (corrigé avec les bonnes réponses du français)
    m = next(x for x in mods if x["key"] == key)
    if not pro.has_access(request.user):
        messages.error(request, "Inscris-toi à Miel Academy pour ouvrir les modules.")
        return redirect("academy_home")
    result = None
    if request.method == "POST":
        what = request.POST.get("action")
        if what in ("read", "exercise"):
            pro.mark(request.user, key, what)
            return redirect("academy_module", key=key)
        if what == "quiz":
            score, passed, detail = pro.grade(request.user, key, request.POST)
            result = {"score": score, "passed": passed, "detail": detail, "answers": {i: request.POST.get(f"q{i}") for i in range(len(m["quiz"]))}}
    idx = [x["key"] for x in mods].index(key)
    prog = next(p for p in pro.progress(request.user) if p["module"]["key"] == key)
    quiz = [{"i": i, "q": q["q"], "a": list(enumerate(q["a"])), "ok": q["ok"],
             "given": (result or {}).get("answers", {}).get(i), "right": result["detail"][i] if result else None} for i, q in enumerate(m["quiz"])]
    return render(request, "pro/module.html", {
        "m": m, "n": idx + 1, "total": len(MODULES), "prog": prog, "quiz": quiz, "result": result, "pass_score": PASS_SCORE,
        "prev": mods[idx - 1] if idx else None, "next": mods[idx + 1] if idx + 1 < len(mods) else None,
        "cert": pro.certificate(request.user), "page": "academy"})


@login_required
@require_POST
def certificate_name(request):
    cert = pro.certificate(request.user)
    name = " ".join(request.POST.get("name", "").split())[:120]
    if cert and name:
        cert.name = name
        cert.save(update_fields=["name"])
        messages.success(request, "Nom du certificat mis à jour.")
    return redirect("academy_home")


@login_required
def certificate_pdf(request):
    cert = pro.certificate(request.user)
    if not cert:
        raise Http404
    from events.services.certificate_pdf import render_certificate
    url = request.build_absolute_uri(f"/certificat/{cert.number}/")
    return FileResponse(render_certificate(cert, url, ui_lang_for(request)), as_attachment=request.GET.get("inline") != "1", filename=f"certificat-miel-{cert.number}.pdf")


def certificate_verify(request, number):
    cert = Certificate.objects.filter(number=number.upper()).first()
    return render(request, "pro/verify.html", {"cert": cert, "number": number})
