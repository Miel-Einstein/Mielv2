"""Pages publiques de Miel (vitrine), pensées pour Google : une adresse par langue et par page.

/fr/, /en/… : accueil ; /fr/mariage/, /it/tarifs/… : pages par événement, tarifs et pros.
Toutes les autres pages de Miel (invitations, mur, écran, espace organisateur) sont marquées « noindex »
par le middleware NoIndexMiddleware : Google n'y montrera jamais les noms ni les adresses des invités.
"""
import json
import re

from django.http import Http404, HttpResponse
from django.shortcuts import redirect, render
from django.templatetags.static import static
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.cache import cache_page

from events.languages import CODES, FLAGS, LOCALES, NAMES
from events.public_content import ACADEMY_UNTIL, CONTENT, PAGES, SERVICE_KEYS, TYPE_PAGES, TYPE_SERVICES
from events.themes import THEMES

PUBLIC_RE = re.compile(r"^/(?:(?:%s)/(?:(?:%s)/)?)?$" % ("|".join(CODES), "|".join(PAGES)))
OPEN_PATHS = ("/robots.txt", "/sitemap.xml", "/static/")
LANG_COOKIE = "miel_pub_lang"


class NoIndexMiddleware:
    """Ajoute « X-Robots-Tag: noindex, nofollow » partout, sauf sur les pages publiques (vie privée des invités)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        path = request.path
        if not (PUBLIC_RE.match(path) or path.startswith(OPEN_PATHS)):
            response["X-Robots-Tag"] = "noindex, nofollow"
        return response


def best_lang(request):
    lang = request.COOKIES.get(LANG_COOKIE)
    if lang in CODES:
        return lang
    for part in request.META.get("HTTP_ACCEPT_LANGUAGE", "").split(","):
        code = part.split(";")[0].strip().lower()[:2]
        if code in CODES:
            return code
    return "fr"


def root(request):
    """« / » : l'espace organisateur pour un connecté, la vitrine dans la bonne langue pour les autres."""
    if request.user.is_authenticated:
        from events.views import home
        return home(request)
    return redirect(f"/{best_lang(request)}/")


def _url(request, lang, page=None):
    return request.build_absolute_uri(f"/{lang}/" + (f"{page}/" if page else ""))


def _ctx(request, lang, page):
    C = CONTENT[lang]
    alternates = [{"lang": code, "url": _url(request, code, page), "flag": FLAGS[code], "name": NAMES[code],
                   "href": f"/{code}/" + (f"{page}/" if page else "")} for code in CODES]
    return {"C": C, "lang": lang, "page": page, "locale": LOCALES[lang], "og_locale": LOCALES[lang].replace("-", "_"), "alternates": alternates,
            "canonical": _url(request, lang, page), "x_default": _url(request, "fr", page),
            "nav": [(p, C["nav"][p]) for p in PAGES], "themes": THEMES, "now": timezone.now(),
            "academy_until": ACADEMY_UNTIL[lang], "signup_url": reverse("signup"), "login_url": reverse("login")}


def _render(request, template, ctx):
    resp = render(request, template, ctx)
    resp.set_cookie(LANG_COOKIE, ctx["lang"], max_age=365 * 24 * 3600, samesite="Lax")
    return resp


def landing(request, lang):
    if lang not in CODES:
        raise Http404
    ctx = _ctx(request, lang, None)
    C = ctx["C"]
    ctx.update({
        "title": C["home_title"], "description": C["home_desc"],
        "types": [(p, C["nav"][p], C["types"][p]["card"]) for p in TYPE_PAGES],
        "services": [C["services"][k] for k in SERVICE_KEYS],
        "price_teaser": [C["tarifs"]["offers"][0], C["tarifs"]["offers"][1], C["tarifs"]["offers"][3]],
        "jsonld": json.dumps([
            {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "Miel",
             "applicationCategory": "LifestyleApplication", "operatingSystem": "Web",
             "description": C["home_desc"], "url": ctx["canonical"], "inLanguage": list(CODES),
             "offers": {"@type": "AggregateOffer", "priceCurrency": "EUR", "lowPrice": "0", "highPrice": "119"}},
            {"@context": "https://schema.org", "@type": "Organization", "name": "Miel", "url": request.build_absolute_uri("/"),
             "logo": request.build_absolute_uri(static("miel/brand/logo-miel-1024.png"))},
            {"@context": "https://schema.org", "@type": "FAQPage",
             "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in C["faq"]]},
        ], ensure_ascii=False),
    })
    return _render(request, "public/landing.html", ctx)


def page(request, lang, slug):
    if lang not in CODES or slug not in PAGES:
        raise Http404
    ctx = _ctx(request, lang, slug)
    C = ctx["C"]
    if slug in TYPE_PAGES:
        T = C["types"][slug]
        ctx.update({"title": T["title"], "description": T["desc"], "T": T,
                    "services": [C["services"][k] for k in TYPE_SERVICES[slug]]})
        template = "public/type.html"
    elif slug == "tarifs":
        T = C["tarifs"]
        ctx.update({"title": T["title"], "description": T["desc"], "T": T})
        template = "public/tarifs.html"
    else:
        T = C["pro"]
        ctx.update({"title": T["title"], "description": T["desc"], "T": T,
                    "academy_price": T["academy_price"].format(academy_until=ACADEMY_UNTIL[lang])})
        template = "public/pro.html"
    ctx["jsonld"] = json.dumps({"@context": "https://schema.org", "@type": "WebPage", "name": ctx["title"],
                                "description": ctx["description"], "url": ctx["canonical"], "inLanguage": lang},
                               ensure_ascii=False)
    return _render(request, template, ctx)


def robots_txt(request):
    lines = ["User-agent: *", "Disallow: /api/", "Disallow: /admin/", "Allow: /",
             f"Sitemap: {request.build_absolute_uri('/sitemap.xml')}"]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain")


@cache_page(3600)
def sitemap_xml(request):
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for slug in [None] + PAGES:
        for lang in CODES:
            out.append("<url><loc>%s</loc>" % _url(request, lang, slug))
            for alt in CODES:
                out.append('<xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (alt, _url(request, alt, slug)))
            out.append('<xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % _url(request, "fr", slug))
            out.append("<changefreq>monthly</changefreq><priority>%s</priority></url>" % ("1.0" if slug is None else "0.8"))
    out.append("</urlset>")
    return HttpResponse("".join(out), content_type="application/xml")


def webmanifest(request):
    """Manifeste du site : nom et icônes (écran d'accueil des téléphones)."""
    from django.http import JsonResponse
    icons = [{"src": static(f"miel/brand/favicon-{n}.png"), "sizes": f"{n}x{n}", "type": "image/png"} for n in (192, 512)]
    return JsonResponse({"name": "Miel", "short_name": "Miel", "start_url": "/", "display": "standalone",
                         "background_color": "#000000", "theme_color": "#000000", "icons": icons},
                        content_type="application/manifest+json")


def favicon(request):
    return redirect(static("miel/brand/favicon.ico"), permanent=True)

