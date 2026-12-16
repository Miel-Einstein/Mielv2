import json
from datetime import time, timedelta

from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase, override_settings
from django.utils import timezone

from events.models import AlertLog, Category, Child, Companion, Event, Guest, Moment, Notification, Purchase, Table
from events.services import alerter, seating
from events.services.defaults import seed_event_defaults


def make_event(**kw):
    user = User.objects.create_user("org", "org@exemple.com", "pw-12345678")
    data = dict(owner=user, type="mariage", offer="mariage_complet", title={"fr": "Awa & Daniel"}, languages=["fr", "en"],
                services=["carte", "tables", "alerter", "mur", "moments", "site", "cadeaux"],
                date=timezone.localdate() + timedelta(days=30), start_time=time(15))
    data.update(kw)
    ev = Event.objects.create(**data)
    seed_event_defaults(ev)
    return user, ev


class SeatingTests(TestCase):
    def setUp(self):
        self.user, self.ev = make_event(kids_table=True, age_with_parents=4, age_kids_max=12)
        self.honor, self.fam = self.ev.categories.filter(is_honor=True).first(), self.ev.categories.filter(is_honor=False).first()

    def guest(self, first, cat, langs=("fr",), comps=0, kids=()):
        g = Guest.objects.create(event=self.ev, first_name=first, last_name="X", category=cat, languages=list(langs))
        for i in range(comps):
            Companion.objects.create(guest=g, first_name=f"C{i}")
        for age in kids:
            Child.objects.create(guest=g, first_name=f"K{age}", age=age)
        return g

    def test_honor_table_and_groups_together(self):
        p = self.guest("Papa", self.honor)
        g = self.guest("Marie", self.fam, comps=2)
        seating.assign(self.ev)
        honor_table = self.ev.tables.get(kind="honor")
        self.assertIn(seating.person_key(p.id, "p"), honor_table.seats)
        t, _ = seating.seat_of(self.ev, seating.person_key(g.id, "p"))
        self.assertIn(seating.person_key(g.id, "c", 1), t.seats)

    def test_kids_by_age(self):
        g = self.guest("Marie", self.fam, kids=(2, 7, 15))
        keys = {p.key: p for p in seating.persons(self.ev)}
        self.assertNotIn(seating.person_key(g.id, "k", 0), keys)  # bébé sans chaise
        self.assertEqual(keys[seating.person_key(g.id, "k", 1)].zone, "kids")
        self.assertEqual(keys[seating.person_key(g.id, "k", 2)].zone, "adult")
        seating.assign(self.ev)
        kt = self.ev.tables.get(kind="kids")
        self.assertEqual(kt.seats[0], seating.SUPERVISOR)
        self.assertIn(seating.person_key(g.id, "k", 1), kt.seats)

    def test_language_affinity(self):
        # Deux tables gardent une place libre : l'invité italophone va vers la table italophone.
        self.guest("B", self.fam, langs=("fr",), comps=2)
        a = self.guest("A", self.fam, langs=("it",), comps=2)
        c = self.guest("C", self.fam, langs=("it",))
        seating.assign(self.ev, {"tables": 3, "capacity": 4, "specials": []})
        ta, _ = seating.seat_of(self.ev, seating.person_key(a.id, "p"))
        tc, _ = seating.seat_of(self.ev, seating.person_key(c.id, "p"))
        self.assertEqual(ta.id, tc.id)

    def test_number_of_tables_and_special_capacities(self):
        for i in range(10):
            self.guest(f"G{i}", self.fam)
        unplaced = seating.assign(self.ev, {"tables": 2, "capacity": 3, "specials": [{"name": "Mariés", "capacity": 2, "kind": "std"}]})
        caps = [t.capacity for t in self.ev.tables.all()]
        self.assertEqual(caps, [2, 3, 3])  # le nombre de tables est respecté
        self.assertEqual(len(unplaced), 2)  # 10 personnes pour 8 places
        self.assertEqual(self.ev.table_config["tables"], 2)

    def test_kids_with_parents_without_kids_table(self):
        g = self.guest("Marie", self.fam, kids=(7,))
        seating.assign(self.ev, {"tables": 1, "capacity": 8, "specials": []})
        t, _ = seating.seat_of(self.ev, seating.person_key(g.id, "k", 0))
        self.assertIsNotNone(t)

    def test_deterministic(self):
        for i in range(12):
            self.guest(f"G{i}", self.fam, comps=i % 2)
        seating.assign(self.ev)
        first = [t.seats for t in self.ev.tables.all()]
        seating.assign(self.ev)
        self.assertEqual(first, [t.seats for t in self.ev.tables.all()])


class ApiTests(TestCase):
    def setUp(self):
        self.user, self.ev = make_event()
        self.client.login(username="org", password="pw-12345678")

    def j(self, method, url, data=None):
        return getattr(self.client, method)(url, data=json.dumps(data or {}), content_type="application/json")

    def test_event_patch_and_translations(self):
        r = self.j("patch", f"/api/e/{self.ev.slug}/", {"title": {"fr": "Fête", "en": "Party"}, "services": ["tables"]})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["title"]["en"], "Party")
        self.assertIn("carte", r.json()["services"])

    def test_site_only_for_weddings(self):
        Event.objects.filter(pk=self.ev.pk).update(offer="beta")  # pas de forfait acheté : le type peut changer
        r = self.j("patch", f"/api/e/{self.ev.slug}/", {"type": "anniversaire"})
        self.assertNotIn("site", r.json()["services"])

    def test_other_user_forbidden(self):
        User.objects.create_user("intrus", password="pw-12345678")
        self.client.logout()
        self.client.login(username="intrus", password="pw-12345678")
        self.assertEqual(self.client.get(f"/api/e/{self.ev.slug}/").status_code, 404)

    def test_rsvp_wall_reactions_flow(self):
        cat = self.ev.categories.filter(is_honor=False).first()
        r = self.j("post", f"/api/p/{self.ev.slug}/rsvp/", {"first_name": "Marie", "last_name": "D", "attending": True, "category": cat.id,
                                                             "companions": ["Jean"], "children": [{"name": "Léa", "age": 6}], "languages": ["fr", "ln"], "lang": "en"})
        self.assertEqual(r.status_code, 201)
        token = r.json()["token"]
        g = Guest.objects.get(token=token)
        self.assertEqual(g.companions.count(), 1)
        self.assertEqual(g.languages, ["fr", "ln"])
        self.assertEqual(self.client.get(r.json()["card_url"].split("8000")[-1]).status_code, 200)
        pdf = self.client.get(r.json()["pdf_url"].split("8000")[-1])
        self.assertEqual(pdf.status_code, 200)
        self.assertTrue(b"".join(pdf.streaming_content).startswith(b"%PDF"))
        w = self.j("post", f"/api/p/{self.ev.slug}/wishes/", {"token": token, "text": "Bravo !"}).json()
        r1 = self.j("post", f"/api/p/{self.ev.slug}/wishes/{w['id']}/react/", {"token": token, "emoji": "❤️"}).json()
        self.assertEqual(r1["reactions"]["❤️"], 1)
        r2 = self.j("post", f"/api/p/{self.ev.slug}/wishes/{w['id']}/react/", {"token": token, "emoji": "❤️"}).json()
        self.assertEqual(r2["reactions"]["❤️"], 0)  # une seule réaction par personne : second clic = retrait
        self.assertEqual(self.j("post", f"/api/p/{self.ev.slug}/wishes/", {"token": "inconnu", "text": "x"}).status_code, 403)
        self.j("post", f"/api/p/{self.ev.slug}/arrived/", {"token": token})
        self.assertTrue(Guest.objects.get(token=token).arrived)

    def test_honor_category_not_selectable_in_rsvp(self):
        honor = self.ev.categories.filter(is_honor=True).first()
        r = self.j("post", f"/api/p/{self.ev.slug}/rsvp/", {"first_name": "X", "category": honor.id})
        self.assertIsNone(Guest.objects.get(token=r.json()["token"]).category)

    def test_moment_needs_photo(self):
        m = Moment.objects.create(event=self.ev, title={"fr": "Baiser"}, kind="reveal")
        self.assertEqual(self.j("post", f"/api/e/{self.ev.slug}/moments/{m.id}/launch/").status_code, 409)
        r = self.j("post", f"/api/e/{self.ev.slug}/moments/{m.id}/launch/", {"as_message": True})
        self.assertEqual(r.status_code, 200)
        live = self.client.get(f"/api/p/{self.ev.slug}/live/").json()
        self.assertEqual(live["moment"]["kind"], "message")

    def test_tables_put_rejects_duplicates_and_unknown(self):
        cat = self.ev.categories.filter(is_honor=False).first()
        g = Guest.objects.create(event=self.ev, first_name="A", category=cat)
        k = seating.person_key(g.id, "p")
        r = self.j("put", f"/api/e/{self.ev.slug}/tables/", [{"capacity": 4, "seats": [k, k, "gX-p", None]}])
        self.assertEqual(r.json()["tables"][0]["seats"], [k, None, None, None])

    def test_role_delete_reassigns_tasks(self):
        r = self.j("post", f"/api/e/{self.ev.slug}/roles/", {"name": "Traiteur", "contacts": [{"name": "Paul", "email": "p@x.com"}]}).json()[0]
        item = self.ev.alerter_items.first()
        self.j("patch", f"/api/e/{self.ev.slug}/alerter/{item.id}/", {"role": r["id"]})
        self.client.delete(f"/api/e/{self.ev.slug}/roles/{r['id']}/?tasks=owner")
        item.refresh_from_db()
        self.assertIsNone(item.role)

    def test_contact_requires_channel(self):
        r = self.j("post", f"/api/e/{self.ev.slug}/roles/", {"name": "X", "contacts": [{"name": "Sans moyen"}]})
        self.assertEqual(r.status_code, 400)


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class AlerterTests(TestCase):
    def test_reminders_budget_and_once_only(self):
        user, ev = make_event(budget=1000, guest_target=10)
        item = ev.alerter_items.first()
        item.due_offset_days = -7
        item.price = 900
        item.save()
        today = ev.date - timedelta(days=14)  # échéance J-7 → rappel « 7 jours avant »
        n = alerter.run_for_event(ev, today)
        self.assertGreaterEqual(n, 2)  # tâche + budget 80 %
        self.assertTrue(mail.outbox)
        self.assertEqual(alerter.run_for_event(ev, today), 0)  # pas de doublon
        self.assertTrue(AlertLog.objects.filter(event=ev, key="budget-80").exists())

    def test_warning_for_missing_photo_and_supervisor(self):
        user, ev = make_event(kids_table=True, supervisor_name="")
        Moment.objects.create(event=ev, title={"fr": "Baiser"}, kind="reveal")
        w = alerter.warnings(ev)
        self.assertTrue(any("Baiser" in x for x in w))
        self.assertTrue(any("surveiller" in x for x in w))


class PageTests(TestCase):
    def test_pages_render(self):
        user, ev = make_event()
        self.client.login(username="org", password="pw-12345678")
        self.assertRedirects(self.client.get(f"/app/e/{ev.slug}/bot/"), f"/app/e/{ev.slug}/?bot=1")
        for url in ["/", f"/app/e/{ev.slug}/", f"/app/e/{ev.slug}/tables/", f"/app/e/{ev.slug}/cadeaux/", f"/e/{ev.slug}/?tpl=B"]:
            self.assertEqual(self.client.get(url).status_code, 200, url)
        self.client.logout()
        for url in [f"/e/{ev.slug}/", f"/e/{ev.slug}/rsvp/", f"/e/{ev.slug}/rsvp/?lang=en", f"/e/{ev.slug}/mur/", f"/e/{ev.slug}/ecran/",
                    f"/e/{ev.slug}/y-aller/", f"/e/{ev.slug}/cadeaux/", f"/i/{ev.share_token}/"]:
            r = self.client.get(url, follow=True)
            self.assertEqual(r.status_code, 200, url)
        ev.site_template = "B"
        ev.save()
        self.assertEqual(self.client.get(f"/e/{ev.slug}/").status_code, 200)
        self.assertEqual(self.client.get(f"/app/e/{ev.slug}/plan.pdf").status_code, 302)  # connexion requise


class AuthTests(TestCase):
    def test_signup_requires_terms(self):
        data = {"username": "awa", "email": "awa@exemple.com", "password": "Miel-secret-2026", "confirmation": "Miel-secret-2026"}
        r = self.client.post("/inscription/", data)
        self.assertContains(r, "accepter les conditions")
        self.assertFalse(User.objects.filter(username="awa").exists())
        r = self.client.post("/inscription/", {**data, "terms_accepted": "1"})
        self.assertRedirects(r, "/")
        self.assertTrue(User.objects.get(username="awa").terms)

    def test_signup_password_mismatch_and_login_page(self):
        r = self.client.post("/inscription/", {"username": "x", "email": "x@exemple.com", "password": "a", "confirmation": "b", "terms_accepted": "1"})
        self.assertContains(r, "identiques")
        self.assertEqual(self.client.get("/connexion/").status_code, 200)


class SiteCTests(TestCase):
    def test_template_c_renders_couple_and_gallery(self):
        u = User.objects.create_user("c", "c@x.co", "pw-12345678")
        ev = Event.objects.create(owner=u, type="mariage", title={"fr": "Awa & Daniel"}, languages=["fr", "en"], services=["carte", "site"], site_template="C",
                                  couple={"p1": {"name": "Awa", "text": {"fr": "Rieuse", "en": "Cheerful"}}, "p2": {"name": "Daniel", "text": {}}})
        r = self.client.get(f"/e/{ev.slug}/?lang=en")
        self.assertContains(r, "c-hero")
        self.assertContains(r, "Cheerful")
        self.assertContains(r, "The couple")
        self.client.force_login(u)
        r = self.client.patch(f"/api/e/{ev.slug}/", data='{"site_template": "Z"}', content_type="application/json")
        self.assertEqual(r.status_code, 400)
        r = self.client.patch(f"/api/e/{ev.slug}/", data='{"couple": {"p1": {"name": "A", "text": {"fr": "x", "de": "y"}}}}', content_type="application/json")
        self.assertEqual(r.status_code, 200)
        ev.refresh_from_db()
        self.assertEqual(ev.couple["p1"]["text"], {"fr": "x"})


class PlanAndBackgroundTests(TestCase):
    def setUp(self):
        from events.services.defaults import seed_event_defaults
        self.u = User.objects.create_user("p", "p@x.co", "pw-12345678")
        self.ev = Event.objects.create(owner=self.u, type="mariage", offer="mariage_complet", title={"fr": "Ruth & Christian"}, languages=["fr"], services=["carte", "tables", "site"])
        seed_event_defaults(self.ev)
        cat = self.ev.categories.filter(is_honor=False).first()
        for i in range(20):
            Guest.objects.create(event=self.ev, first_name=f"Invité{i}", last_name="Test", attending=True, category=cat)
        self.client.force_login(self.u)

    def test_plan_downloads_and_themes(self):
        from events.services import seating
        seating.assign(self.ev, {"tables": 3, "capacity": 8, "specials": []})
        r = self.client.post(f"/api/e/{self.ev.slug}/tables/theme/", data='{"theme": "vertus_versets"}', content_type="application/json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual([t["name"] for t in r.json()["tables"]], ["Amour", "Foi", "Complicité"])
        # les noms et versets restent après une nouvelle répartition
        seating.assign(self.ev, {"tables": 3, "capacity": 8, "specials": []})
        self.assertEqual(self.ev.tables.first().quote_ref, "1 Corinthiens 13:8")
        for style in ("jardin", "nuit", "minimal"):
            r = self.client.get(f"/app/e/{self.ev.slug}/plan.svg?style={style}")
            self.assertEqual(r["Content-Type"], "image/svg+xml; charset=utf-8")
            body = r.content.decode()
            self.assertIn("PLAN DE TABLE", body)
            self.assertIn("Invité0 Test", body)
            self.assertIn("1 CORINTHIENS 13:8", body)
        r = self.client.get(f"/app/e/{self.ev.slug}/plan.pdf?style=nuit")
        self.assertEqual(b"".join(r.streaming_content)[:4], b"%PDF")

    def test_site_background(self):
        self.ev.site_template = "C"
        self.ev.save()
        r = self.client.patch(f"/api/e/{self.ev.slug}/", data='{"site_bg": {"mode": "gradient", "c1": "#123456", "c2": "javascript:x", "veil": 200, "scope": "site"}}', content_type="application/json")
        self.assertEqual(r.status_code, 200)
        self.ev.refresh_from_db()
        self.assertEqual(self.ev.site_bg["c2"], "#e7d4ad")
        self.assertEqual(self.ev.site_bg["veil"], 85)
        self.assertContains(self.client.get(f"/e/{self.ev.slug}/"), "linear-gradient(160deg,#123456,#e7d4ad)")
        self.assertNotContains(self.client.get(f"/e/{self.ev.slug}/rsvp/"), "160deg,#123456")  # seulement le site
        self.assertNotContains(self.client.get("/connexion/"), "#123456")


class PlanListTests(PlanAndBackgroundTests):
    def test_list_layouts_and_custom_header(self):
        from events.services import seating
        seating.assign(self.ev, {"tables": 3, "capacity": 8, "specials": []})
        hdr = {"monogram": "R | C", "stats": False, "texts": {"fr": {"title": "Trouvez votre table", "tagline": "", "place": "Yaoundé"}, "de": {"title": "x"}}}
        r = self.client.patch(f"/api/e/{self.ev.slug}/", data=json.dumps({"plan_header": hdr}), content_type="application/json")
        self.assertEqual(r.status_code, 200)
        self.assertNotIn("de", r.json()["plan_header"]["texts"])
        body = self.client.get(f"/app/e/{self.ev.slug}/plan.svg?layout=alpha&sort=nom").content.decode()
        self.assertIn("TROUVEZ VOTRE TABLE", body)
        self.assertIn("TEST Invité0", body)
        self.assertNotIn("Merci de célébrer", body)
        self.assertNotIn("invités", body)  # nombre d'invités masqué
        body = self.client.get(f"/app/e/{self.ev.slug}/plan.svg?layout=table").content.decode()
        self.assertIn("Invité0 Test", body)
        r = self.client.get(f"/app/e/{self.ev.slug}/plan.pdf?layout=alpha")
        self.assertEqual(b"".join(r.streaming_content)[:4], b"%PDF")
        self.assertEqual(self.client.get(f"/api/e/{self.ev.slug}/plan-header/").json()["fr"]["title"], "PLAN DE TABLE")


class ThemeTests(TestCase):
    def test_palette_applies_to_app_and_guest_pages_not_login(self):
        u = User.objects.create_user("t", "t@x.co", "pw-12345678")
        ev = Event.objects.create(owner=u, type="anniversaire", title={"fr": "Fête"}, languages=["fr"], services=["carte"])
        self.client.force_login(u)
        self.assertEqual(self.client.post("/api/me/theme/", data='{"theme": "rouge-vif"}', content_type="application/json").status_code, 400)
        self.assertEqual(self.client.post("/api/me/theme/", data='{"theme": "ivoire"}', content_type="application/json").status_code, 200)
        self.assertContains(self.client.get(f"/app/e/{ev.slug}/"), 'data-theme="ivoire"')
        self.client.logout()
        self.assertContains(self.client.get(f"/e/{ev.slug}/rsvp/"), 'data-theme="ivoire"')  # invités : palette de l'organisateur
        self.assertNotContains(self.client.get("/connexion/"), "data-theme")


class CardTemplatesTests(TestCase):
    def setUp(self):
        from io import BytesIO
        from django.core.files.base import ContentFile
        from PIL import Image
        self.u = User.objects.create_user("k", "k@x.co", "pw-12345678")
        self.ev = Event.objects.create(owner=self.u, type="mariage", offer="mariage_complet", title={"fr": "Awa & Daniel", "en": "Awa & Daniel"}, languages=["fr", "en"], services=["carte", "mur"],
                                       date=timezone.localdate() + timedelta(days=10), card_message={"fr": "Merci d'être là"})
        b = BytesIO(); Image.new("RGB", (1200, 600), (120, 40, 40)).save(b, "JPEG")
        self.ev.cover_image.save("c.jpg", ContentFile(b.getvalue()))
        self.g = Guest.objects.create(event=self.ev, first_name="Marie", last_name="Dupont", attending=True)

    def test_photo_cards_render_with_clickable_qr_and_pdf(self):
        for tpl in ("luxe", "scandinave", "botanique"):
            self.ev.card_template = tpl
            self.ev.save()
            r = self.client.get(f"/e/{self.ev.slug}/carte/{self.g.token}/?lang=fr")
            self.assertContains(r, f'<a class="qr" href="')
            self.assertContains(r, f"?g={self.g.token}")
            self.assertContains(r, 'class="fimg"')
            pdf = b"".join(self.client.get(f"/e/{self.ev.slug}/carte/{self.g.token}/pdf/").streaming_content)
            self.assertTrue(pdf.startswith(b"%PDF"))
            self.assertIn(b"/URI", pdf)  # le QR code du PDF est un lien
        self.ev.card_template = "luxe"
        self.ev.save()
        self.assertContains(self.client.get(f"/e/{self.ev.slug}/carte/{self.g.token}/?lang=fr"), "J-10")

    def test_focus_api_and_crop(self):
        from events.services.images import focus_crop
        self.client.force_login(self.u)
        r = self.client.patch(f"/api/e/{self.ev.slug}/", data=json.dumps({"cover_focus": {"cover_image": {"x": 150, "y": 20, "z": 9}}, "card_template": "luxe"}), content_type="application/json")
        self.assertEqual(r.json()["cover_focus"]["cover_image"], {"x": 100.0, "y": 20.0, "z": 3.0})
        self.assertEqual(self.client.patch(f"/api/e/{self.ev.slug}/", data='{"card_template": "zzz"}', content_type="application/json").status_code, 400)
        with self.ev.cover_image.open("rb") as f:
            im = focus_crop(f, 3 / 4, {"x": 100, "y": 50, "z": 2})
        self.assertAlmostEqual(im.size[0] / im.size[1], 0.75, places=2)
        self.assertEqual(self.client.get(f"/app/e/{self.ev.slug}/carte-apercu/?lang=en").status_code, 200)


class InterfaceLanguageTests(TestCase):
    def test_signup_login_api_and_alert_language(self):
        from django.core import mail
        from events.models import UserSettings, Contact, Role, AlerterItem
        from events.services import alerter
        self.client.cookies["miel_ui"] = "it"
        r = self.client.get("/connexion/")
        self.assertContains(r, "dataset.ui='it'")
        self.assertContains(r, "ui-it.js")
        data = {"username": "giulia", "email": "g@x.co", "password": "Miel-secret-2026", "confirmation": "Miel-secret-2026", "terms_accepted": "1"}
        self.client.post("/inscription/", data)
        u = User.objects.get(username="giulia")
        self.assertEqual(u.miel_settings.ui_lang, "it")
        self.assertEqual(self.client.post("/api/me/ui-lang/", data='{"lang": "xx"}', content_type="application/json").status_code, 400)
        r = self.client.post("/api/me/ui-lang/", data='{"lang": "en"}', content_type="application/json")
        self.assertEqual(r.cookies["miel_ui"].value, "en")
        u.refresh_from_db()
        self.assertEqual(u.miel_settings.ui_lang, "en")
        # navigateur en lingala, sans cookie : page de connexion en lingala
        c2 = self.client_class()
        self.assertContains(c2.get("/connexion/", HTTP_ACCEPT_LANGUAGE="ln-CG,fr;q=0.8"), "dataset.ui='ln'")
        # tâches de départ et rappels dans la langue de chacun
        ev = Event.objects.create(owner=u, type="mariage", title={"fr": "Fête"}, languages=["fr"], services=["alerter"], date=timezone.localdate())
        from events.services.defaults import seed_event_defaults
        seed_event_defaults(ev)
        self.assertTrue(ev.alerter_items.filter(title="Set the budget").exists())
        role = Role.objects.create(event=ev, name="Fleurs")
        tante = Contact.objects.create(event=ev, name="Tante Rose", emails=["rose@x.co"], language="it", consent=True)
        role.contacts.add(tante)
        AlerterItem.objects.create(event=ev, title="Fleuriste", due_offset_days=0, role=role)
        mail.outbox.clear()
        alerter.run_for_event(ev)
        subjects = {m.to[0]: m.subject for m in mail.outbox}
        self.assertEqual(subjects["rose@x.co"], "⏰ Promemoria: Fleuriste")
        self.assertEqual(subjects["g@x.co"], "⏰ Reminder: Fleuriste")


class TelegramLinkTests(TestCase):
    def setUp(self):
        self.u = User.objects.create_user("tg", "tg@x.co", "pw-12345678")
        self.ev = Event.objects.create(owner=self.u, type="mariage", title={"fr": "Awa & Daniel"}, languages=["fr"], services=["mur"])
        self.client.force_login(self.u)

    @override_settings(TELEGRAM_BOT_TOKEN="", TELEGRAM_BOT_USERNAME="MielBot", TELEGRAM_WEBHOOK_SECRET="s" * 20)
    def test_token_links_group_and_channel_then_photos_go_to_all(self):
        from unittest import mock
        from events.models import TelegramChannel
        data = self.client.get(f"/api/e/{self.ev.slug}/telegram/").json()
        tok = data["token"]
        self.assertRegex(tok, r"^[a-f0-9]{64}$")
        self.assertEqual(data["group_link"], f"https://t.me/MielBot?startgroup={tok}")
        hook = "/telegram/webhook/" + "s" * 20 + "/"
        self.assertEqual(self.client.post("/telegram/webhook/mauvais-secret/", data="{}", content_type="application/json").status_code, 404)
        upd = {"update_id": 1, "message": {"message_id": 5, "chat": {"id": -100123, "type": "supergroup", "title": "Famille Mbala"}, "text": "token: " + tok}}
        self.assertEqual(self.client.post(hook, data=json.dumps(upd), content_type="application/json").status_code, 200)
        upd2 = {"update_id": 2, "channel_post": {"message_id": 9, "chat": {"id": -100999, "type": "channel", "title": "Photos du mariage"}, "text": f"/start@MielBot {tok}"}}
        self.client.post(hook, data=json.dumps(upd2), content_type="application/json")
        self.assertEqual(sorted(self.ev.telegram_channels.values_list("title", flat=True)), ["Famille Mbala", "Photos du mariage"])
        # un mauvais jeton ou une conversation privée ne relient rien
        self.client.post(hook, data=json.dumps({"update_id": 3, "message": {"message_id": 1, "chat": {"id": 7, "type": "private"}, "text": tok}}), content_type="application/json")
        self.assertEqual(self.ev.telegram_channels.count(), 2)
        # le mur affiche les groupes et la photo part vers les deux
        self.assertContains(self.client.get(f"/e/{self.ev.slug}/mur/"), "Famille Mbala")
        g = Guest.objects.create(event=self.ev, first_name="Paul", last_name="M", attending=True)
        from django.core.files.uploadedfile import SimpleUploadedFile
        with mock.patch("events.services.notify.send_telegram_media", return_value=True) as send:
            r = self.client.post(f"/api/p/{self.ev.slug}/media/", {"token": g.token, "file": SimpleUploadedFile("a.jpg", b"img", content_type="image/jpeg")})
        self.assertEqual(r.json()["sent"], 2)
        self.assertEqual({c.args[0] for c in send.call_args_list}, {"-100123", "-100999"})
        # le bot retiré du groupe : groupe désactivé ; nouveau jeton : l'ancien ne marche plus
        self.client.post(hook, data=json.dumps({"update_id": 4, "my_chat_member": {"chat": {"id": -100123}, "new_chat_member": {"status": "kicked"}}}), content_type="application/json")
        self.assertFalse(TelegramChannel.objects.get(chat_id="-100123").active)
        new = self.client.post(f"/api/e/{self.ev.slug}/telegram/", data='{"regenerate": true}', content_type="application/json").json()["token"]
        self.assertNotEqual(new, tok)


class HelpAndPasswordTests(TestCase):
    def setUp(self):
        from events.services.help import load_builtin
        load_builtin()
        self.u = User.objects.create_user("h", "h@x.co", "pw-12345678")
        self.client.force_login(self.u)

    def ask(self, q, **kw):
        return self.client.post("/api/help/ask/", data=json.dumps({"q": q, **kw}), content_type="application/json").json()

    def test_answers_context_actions_feedback_and_unknown(self):
        from events.models import HelpEntry, UnansweredQuestion
        r = self.ask("le pop-up du bot a disparu", lang="fr")
        self.assertEqual(r["found"]["question"], "Comment rouvrir l'assistant Miel ?")
        self.assertEqual(r["found"]["actions"][0]["flash"], "#botFab")
        r = self.ask("how much does it cost", lang="en")
        self.assertIn("€119", r["found"]["answer"])
        r = self.ask("comment remplir cette section ?", lang="fr", context="bot:enfants")
        self.assertIn("table des enfants", r["found"]["answer"])
        eid = r["found"]["id"]
        self.client.post(f"/api/help/{eid}/feedback/", data='{"useful": true}', content_type="application/json")
        self.assertEqual(HelpEntry.objects.get(pk=eid).helpful, 1)
        # question hors sujet : enregistrée (et comptée si elle revient)
        for _ in range(2):
            r = self.ask("Quelle est la recette du poulet moambe ?", lang="fr", context="panel")
        self.assertIsNone(r["found"])
        q = UnansweredQuestion.objects.get()
        self.assertEqual((q.count, q.context, q.user), (2, "panel", self.u))
        # l'admin crée la réponse : elle sert tout de suite
        HelpEntry.objects.create(question={"fr": "Recette du moambe ?"}, answer={"fr": "Miel ne fait pas encore la cuisine 😄"}, keywords="recette poulet moambe cuisine")
        self.assertIn("cuisine", self.ask("recette du poulet moambe", lang="fr")["found"]["answer"])
        self.assertIn("Chaque étape", self.client.get("/api/help/here/?context=bot:inconnue&lang=fr").json()["answer"])

    def test_admin_prefills_from_unanswered(self):
        from events.models import UnansweredQuestion
        self.u.is_staff = self.u.is_superuser = True
        self.u.save()
        q = UnansweredQuestion.objects.create(text="Comment imprimer les badges ?", normalized="comment imprimer les badges", context="panel")
        self.assertContains(self.client.get("/admin/events/unansweredquestion/"), "Créer la réponse")
        self.assertContains(self.client.get(f"/admin/events/helpentry/add/?from_question={q.pk}"), "imprimer")

    def test_password_reset_mail_in_interface_language(self):
        from django.core import mail
        self.client.logout()
        self.client.cookies["miel_ui"] = "it"
        self.assertContains(self.client.get("/connexion/"), "/mot-de-passe-oublie/")
        r = self.client.post("/mot-de-passe-oublie/", {"email": "h@x.co"})
        self.assertRedirects(r, "/mot-de-passe-oublie/envoye/")
        self.assertEqual(mail.outbox[0].subject, "Miel · Reimposta la password")
        link = [l for l in mail.outbox[0].body.split() if "/mot-de-passe/" in l][0]
        r = self.client.get(link.replace("http://testserver", ""), follow=True)
        self.assertContains(r, "new_password1")
        r = self.client.post(r.redirect_chain[-1][0], {"new_password1": "Nuovo-miele-2027", "new_password2": "Nuovo-miele-2027"})
        self.assertRedirects(r, "/mot-de-passe/termine/")
        self.assertTrue(self.client.login(username="h", password="Nuovo-miele-2027"))


class CreateAndHelpVoiceTests(TestCase):
    def test_double_submit_creates_one_event(self):
        u = User.objects.create_user("dbl", "d@x.co", "pw-12345678")
        self.client.force_login(u)
        r1 = self.client.post("/app/nouveau/")
        r2 = self.client.post("/app/nouveau/")
        self.assertEqual(u.events.count(), 1)
        self.assertEqual(r1["Location"], r2["Location"])

    def test_identity_and_terms_questions(self):
        from events.services.help import load_builtin, search
        load_builtin(update=True)
        for q, key in [("qu'est-ce que Miel ?", "about"), ("qui es-tu", "about"), ("Who are you?", "about"),
                       ("comment ça marche", "about-how"), ("que disent les conditions d'utilisation", "terms"),
                       ("qui est responsable si bug", "terms-bugs")]:
            best, _, _ = search(q, "fr", "")
            self.assertEqual(best and best.key, key, q)
        self.assertIsNone(search("quelle est la capitale du Japon", "fr", "")[0])


class RedactTests(TestCase):
    def test_bot_token_is_masked_in_logs(self):
        import logging
        from events.redact import RedactSecretsFilter, redact
        tok = "1234567890:AAFakeFakeFakeFakeFakeFakeFakeFake12"
        self.assertNotIn("AAFake", redact(f"https://api.telegram.org/bot{tok}/getMe"))
        rec = logging.LogRecord("x", logging.WARNING, __file__, 1, "erreur %s", (f"/bot{tok}/sendMessage",), None)
        RedactSecretsFilter().filter(rec)
        self.assertNotIn("AAFake", rec.getMessage())
        self.assertIn("1234…:••••", rec.getMessage())


class TrashTests(TestCase):
    def setUp(self):
        from django.core.files.base import ContentFile
        from events.models import Event
        self.u = User.objects.create_user("own", "o@x.co", "pw-12345678")
        self.client.force_login(self.u)
        self.e = Event.objects.create(owner=self.u, slug="fete-test", title={"fr": "Awa & Daniel", "en": "Awa and Daniel"})
        self.e.cover_image.save("c.jpg", ContentFile(b"jpg"), save=True)
        self.path = self.e.cover_image.path

    def test_wrong_name_keeps_event(self):
        self.client.post("/app/e/fete-test/supprimer/", {"confirm": "autre"})
        self.assertEqual(self.u.events.count(), 1)

    def test_trash_restore_purge(self):
        import os
        from events.models import Event
        self.client.post("/app/e/fete-test/supprimer/", {"confirm": "  awa &  daniel "})
        self.assertEqual(self.u.events.count(), 0)
        self.assertEqual(self.client.get("/e/fete-test/").status_code, 404)
        self.assertContains(self.client.get("/"), "Corbeille")
        z = self.client.get("/app/e/fete-test/copie.zip")
        self.assertEqual(z["Content-Type"], "application/zip")
        self.client.post("/app/e/fete-test/restaurer/")
        self.assertEqual(self.u.events.count(), 1)
        self.client.post("/app/e/fete-test/supprimer/", {"confirm": "Awa and Daniel"})
        self.client.post("/app/e/fete-test/supprimer-definitivement/")
        self.assertFalse(Event.all_objects.filter(slug="fete-test").exists())
        self.assertFalse(os.path.exists(self.path))

    def test_purge_after_30_days(self):
        from datetime import timedelta
        from django.utils import timezone
        from events.models import Event
        from events.services.trash import purge_expired
        Event.all_objects.filter(pk=self.e.pk).update(deleted_at=timezone.now() - timedelta(days=31))
        self.assertEqual(purge_expired(), 1)
        self.assertFalse(Event.all_objects.filter(pk=self.e.pk).exists())

    def test_other_user_cannot_delete(self):
        other = User.objects.create_user("x", "x@x.co", "pw-12345678")
        self.client.force_login(other)
        r = self.client.post("/app/e/fete-test/supprimer/", {"confirm": "Awa & Daniel"})
        self.assertEqual(r.status_code, 404)


class SiteConfigTests(TestCase):
    def setUp(self):
        from events import config
        config.clear()
        self.admin = User.objects.create_superuser("boss", "boss@x.co", "pw-12345678")
        self.client.force_login(self.admin)

    def tearDown(self):
        from events import config
        config.clear()

    def test_secret_encrypted_masked_and_kept(self):
        from django.test import override_settings
        from events.config import cfg
        from events.models import SiteConfig
        url = "/admin/events/siteconfig/1/change/"
        SiteConfig.load()
        tok = "1234567890:AAFakeFakeFakeFakeFakeFakeFakeFake12"
        data = {"telegram_bot_token": tok, "telegram_bot_username": "@MielProdBOT", "email_use_tls": "on",
                "ai_model": "claude-haiku-5-5", "ai_daily_limit": "30", "_continue": "1"}
        self.client.post(url, data)
        obj = SiteConfig.load()
        self.assertTrue(obj.telegram_bot_token.startswith("enc:v1:"))
        self.assertNotIn("AAFake", obj.telegram_bot_token)
        self.assertTrue(obj.telegram_webhook_secret)  # créé tout seul
        self.assertEqual(cfg("TELEGRAM_BOT_TOKEN"), tok)
        self.assertEqual(cfg("TELEGRAM_BOT_USERNAME"), "MielProdBOT")
        page = self.client.get(url).content.decode()
        self.assertNotIn("AAFake", page)
        self.assertIn("ke12", page)
        data.pop("telegram_bot_token")
        self.client.post(url, data)  # champ vide → on garde
        self.assertEqual(cfg("TELEGRAM_BOT_TOKEN"), tok)
        self.client.post(url, {**data, "telegram_bot_token__clear": "on"})
        with override_settings(TELEGRAM_BOT_TOKEN="from-env"):
            self.assertEqual(cfg("TELEGRAM_BOT_TOKEN"), "from-env")  # vide → .env

    def test_bad_token_rejected_and_staff_blocked(self):
        from events.models import SiteConfig
        SiteConfig.load()
        r = self.client.post("/admin/events/siteconfig/1/change/", {"telegram_bot_token": "pas-un-token", "ai_daily_limit": "30"})
        self.assertContains(r, "token de bot Telegram")
        staff = User.objects.create_user("staff", "s@x.co", "pw-12345678", is_staff=True)
        self.client.force_login(staff)
        self.assertIn(self.client.get("/admin/events/siteconfig/1/change/").status_code, (302, 403))


class EmailVerificationTests(TestCase):
    def setUp(self):
        from events import config
        config.clear()

    def _signup(self, lang="it"):
        self.client.cookies["miel_ui"] = lang
        return self.client.post("/inscription/", {"username": "nouveau", "email": "nouveau@x.co", "password": "Tr3s-Long-Mdp!",
                                                 "confirmation": "Tr3s-Long-Mdp!", "terms_accepted": "1"})

    def test_full_flow(self):
        import re
        from django.core import mail
        from django.test import override_settings
        with override_settings(EMAIL_HOST="smtp.gmail.com", EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend"):
            r = self._signup("it")
            self.assertRedirects(r, "/inscription/verifie-ta-boite/")
            u = User.objects.get(username="nouveau")
            self.assertFalse(u.is_active)
            self.assertEqual(len(mail.outbox), 1)
            self.assertIn("Attiva il tuo account", mail.outbox[0].subject)
            link = re.search(r"http://testserver(/activer/[^/\s]+/)", mail.outbox[0].body).group(1)
            # connexion refusée avec un message clair
            r = self.client.post("/connexion/", {"username": "nouveau", "password": "Tr3s-Long-Mdp!"})
            self.assertContains(r, "pas encore activé")
            # GET n'active pas (antivirus de messagerie)
            self.client.get(link)
            u.refresh_from_db(); self.assertFalse(u.is_active)
            r = self.client.post(link)
            self.assertRedirects(r, "/")
            u.refresh_from_db(); self.assertTrue(u.is_active)
            # lien à usage unique
            self.assertContains(self.client.get(link), "déjà activé")

    def test_expired_and_replaced_and_rate_limit(self):
        import re
        from datetime import timedelta
        from django.core import mail
        from django.test import override_settings
        from django.utils import timezone
        from events.models import EmailVerification
        with override_settings(EMAIL_HOST="smtp.gmail.com", EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend"):
            self._signup("fr")
            first = re.search(r"(/activer/[^/\s]+/)", mail.outbox[0].body).group(1)
            self.client.post("/inscription/renvoyer/")  # moins d'une minute : refusé
            self.assertEqual(len(mail.outbox), 1)
            EmailVerification.objects.update(created_at=timezone.now() - timedelta(minutes=2))
            self.client.post("/inscription/renvoyer/")
            self.assertEqual(len(mail.outbox), 2)
            self.assertContains(self.client.get(first), "remplacé")
            second = re.search(r"(/activer/[^/\s]+/)", mail.outbox[1].body).group(1)
            EmailVerification.objects.update(expires_at=timezone.now() - timedelta(minutes=1))
            self.assertContains(self.client.get(second), "expiré")

    def test_no_mail_server_means_no_verification(self):
        r = self._signup("fr")
        self.assertRedirects(r, "/")
        self.assertTrue(User.objects.get(username="nouveau").is_active)


class WishGifTests(TestCase):
    def test_only_giphy_urls(self):
        from events.views_api import clean_gif
        ok = clean_gif({"id": "abc", "url": "https://media2.giphy.com/media/v1.Y2lkPTc5MGI3NjEx/abc123/200w.gif?cid=790b7611&rid=200w.gif&ct=g", "w": 200, "h": 150})
        self.assertEqual(ok["w"], 200)
        for bad in ["https://evil.com/a.gif", "javascript:alert(1)", "https://media.giphy.com.evil.com/media/x/y.gif",
                    "https://media.giphy.com/media/abc/../../x.gif\"><script>", None, "x"]:
            self.assertIsNone(clean_gif({"url": bad}))
        self.assertIsNone(clean_gif("nope"))

    def test_wish_with_gif_only(self):
        from events.models import Event, Guest
        u = User.objects.create_user("g", "g@x.co", "pw-12345678")
        e = Event.objects.create(owner=u, slug="gif-test", title={"fr": "T"}, services=["mur"])
        g = Guest.objects.create(event=e, first_name="Ana")
        url = "https://media.giphy.com/media/abc123/giphy.gif"
        r = self.client.post("/api/p/gif-test/wishes/", {"token": g.token, "text": "", "gif": {"id": "abc123", "url": url}}, content_type="application/json")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json()["gif"]["url"], url)
        r = self.client.post("/api/p/gif-test/wishes/", {"token": g.token, "text": "", "gif": {"url": "https://evil.com/x.gif"}}, content_type="application/json")
        self.assertEqual(r.status_code, 400)


class AccessibilityTests(TestCase):
    def setUp(self):
        from events.models import Event
        self.u = User.objects.create_user("acc", "a@x.co", "pw-12345678")
        self.e = Event.objects.create(owner=self.u, slug="acc-test", title={"fr": "T"}, languages=["fr"], services=["carte", "mur"])

    def _rsvp(self, needs):
        return self.client.post("/api/p/acc-test/rsvp/", {"first_name": "Ana", "attending": True, "lang": "fr", "needs": needs},
                                content_type="application/json")

    def test_needs_off_by_default(self):
        from events.models import Guest
        self._rsvp({"hearing": True, "diet": "sans gluten"})
        self.assertEqual(Guest.objects.get().needs, {})
        self.assertNotContains(self.client.get("/e/acc-test/rsvp/"), "needs-box")

    def test_only_chosen_needs_kept(self):
        from events.models import Guest
        self.e.access_needs = ["hearing", "diet"]
        self.e.save()
        self.assertContains(self.client.get("/e/acc-test/rsvp/"), "needs-box")
        self._rsvp({"hearing": True, "sign_language": "LSF", "diet": "sans gluten", "mobility": True, "other": "x"})
        self.assertEqual(Guest.objects.get().needs, {"hearing": True, "sign_language": "LSF", "diet": "sans gluten"})

    def test_captions_owner_only(self):
        self.assertIn(self.client.post("/api/e/acc-test/captions/", {"text": "x"}, content_type="application/json").status_code, (302, 403))
        self.client.force_login(self.u)
        self.assertEqual(self.client.post("/api/e/acc-test/captions/", {"text": "Bonsoir à tous"}, content_type="application/json").status_code, 200)
        live = self.client.get("/api/p/acc-test/live/").json()
        self.assertEqual(live["captions"][-1]["text"], "Bonsoir à tous")


class AIAssistantTests(TestCase):
    def setUp(self):
        from events import config
        from events.services.help import load_builtin
        config.clear()
        load_builtin(update=True)
        self.u = User.objects.create_user("ia", "ia@x.co", "pw-12345678")
        self.client.force_login(self.u)

    def tearDown(self):
        from events import config
        config.clear()

    def _resp(self, payload):
        import json
        from unittest import mock
        r = mock.Mock(ok=True, status_code=200)
        r.json.return_value = {"content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False)}], "usage": {"input_tokens": 100, "output_tokens": 20}}
        return r

    def ask(self, q):
        return self.client.post("/api/help/ask/", {"q": q, "lang": "fr"}, content_type="application/json").json()

    def test_disabled_uses_keywords(self):
        self.assertEqual(self.ask("comment télécharger le plan de table")["found"]["id"] is not None, True)

    def test_ai_answer_with_actions_and_feedback(self):
        from unittest import mock
        from django.test import override_settings
        from events.models import AIAnswer
        with override_settings(AI_ENABLED=True, AI_API_KEY="k" * 30), \
             mock.patch("events.services.ai.requests.post", return_value=self._resp({"trouve": True, "cle": "tables-download", "reponse": "Touche ⤓ Télécharger le plan."})) as post:
            d = self.ask("je veux imprimer mes tables")
        self.assertTrue(d["found"]["ai"])
        self.assertEqual(d["found"]["answer"], "Touche ⤓ Télécharger le plan.")
        self.assertTrue(d["found"]["actions"])
        sent = post.call_args.kwargs["json"]
        self.assertIn("CONNAISSANCES", sent["messages"][0]["content"])
        a = AIAnswer.objects.get()
        self.client.post(f"/api/help/ai/{a.id}/feedback/", {"useful": False}, content_type="application/json")
        a.refresh_from_db()
        self.assertIs(a.useful, False)

    def test_api_down_falls_back(self):
        import requests
        from unittest import mock
        from django.test import override_settings
        with override_settings(AI_ENABLED=True, AI_API_KEY="k" * 30), mock.patch("events.services.ai.requests.post", side_effect=requests.ConnectionError("x")):
            d = self.ask("comment télécharger le plan de table")
        self.assertIsNotNone(d["found"])
        self.assertNotIn("ai", d["found"])

    def test_daily_limit(self):
        from unittest import mock
        from django.test import override_settings
        with override_settings(AI_ENABLED=True, AI_API_KEY="k" * 30, AI_DAILY_LIMIT=1), \
             mock.patch("events.services.ai.requests.post", return_value=self._resp({"trouve": True, "cle": None, "reponse": "ok"})):
            self.assertTrue(self.ask("question un")["found"]["ai"])
            d = self.ask("comment télécharger le plan de table")
        self.assertNotIn("ai", d["found"] or {})

    def test_suggest_and_publish(self):
        from unittest import mock
        from django.test import override_settings
        from events.models import HelpEntry, HelpSuggestion, UnansweredQuestion
        from events.services import ai
        q = UnansweredQuestion.objects.create(text="Puis-je imprimer des menus ?", normalized="menus", lang="fr")
        sugg = {"type": "new", "cible": None, "cle": "menus", "categorie": "tables", "mots_cles": "menu menus imprimer",
                "question": {"fr": "Puis-je imprimer des menus ?", "en": "Can I print menus?"},
                "reponse": {"fr": "Pas encore : je ne fais pas les menus.", "en": "Not yet."}, "raison": "Nouvelle demande"}
        with override_settings(AI_API_KEY="k" * 30), mock.patch("events.services.ai.requests.post", return_value=self._resp(sugg)):
            self.assertEqual(ai.make_suggestions(), 1)
        s = HelpSuggestion.objects.get()
        self.assertEqual(s.status, "pending")
        e = ai.publish(s, self.u)
        self.assertEqual(HelpEntry.objects.get(pk=e.pk).answer["fr"], "Pas encore : je ne fais pas les menus.")
        q.refresh_from_db()
        self.assertEqual(q.resolved_id, e.id)


class AlerterFitTests(TestCase):
    """Les échéances de départ s'adaptent au temps qui reste ; celles choisies à la main ne bougent plus."""

    def setUp(self):
        from django.contrib.auth.models import User
        from events.services.defaults import seed_event_defaults
        self.u = User.objects.create_user("fit", password="x-pass-123")
        self.ev = Event.objects.create(owner=self.u, type="mariage", title={"fr": "M"})
        seed_event_defaults(self.ev)
        self.client.force_login(self.u)

    def items(self):
        return {i.title: i for i in self.ev.alerter_items.filter(kind="task")}

    def test_no_date_keeps_model(self):
        self.assertEqual(self.items()["Fixer le budget"].due_offset_days, -365)

    def test_short_lead_compresses_far_tasks_only(self):
        from datetime import timedelta
        from django.utils import timezone
        d = (timezone.localdate() + timedelta(days=60)).isoformat()
        r = self.client.patch(f"/api/e/{self.ev.slug}/", data={"date": d}, content_type="application/json")
        self.assertEqual(r.status_code, 200)
        it = self.items()
        self.assertEqual(it["Fixer le budget"].due_offset_days, -60)        # aujourd'hui, pas dans le passé
        self.assertEqual(it["Plan de table définitif"].due_offset_days, -30)  # proche : inchangé
        self.assertEqual(it["Payer les soldes"].due_offset_days, -7)
        offs = [it[t].due_offset_days for t in ("Fixer le budget", "Réserver la salle", "Alliances", "Envoyer les invitations")]
        self.assertEqual(offs, sorted(offs))                                 # même ordre
        self.assertTrue(all(o >= -60 for o in offs))

    def test_manual_date_is_kept(self):
        from datetime import timedelta
        from django.utils import timezone
        today = timezone.localdate()
        self.client.patch(f"/api/e/{self.ev.slug}/", data={"date": (today + timedelta(days=60)).isoformat()}, content_type="application/json")
        i = self.items()["Alliances"]
        want = today + timedelta(days=10)
        r = self.client.patch(f"/api/e/{self.ev.slug}/alerter/{i.id}/", data={"due_date": want.isoformat()}, content_type="application/json")
        self.assertEqual(r.json()["data"]["due_date"] if "data" in r.json() else r.json()["due_date"], want.isoformat())
        self.client.patch(f"/api/e/{self.ev.slug}/", data={"date": (today + timedelta(days=200)).isoformat()}, content_type="application/json")
        i.refresh_from_db()
        self.assertIsNotNone(i.due_at)          # date choisie à la main : elle ne bouge plus
        self.assertFalse(i.is_auto)
        self.assertEqual(i.due_date, want)
        self.assertEqual(self.items()["Fixer le budget"].due_offset_days, -200)


class SchedulerTests(TestCase):
    """Planificateur intégré : tâches dues, réservation, déclenchement par les visites."""

    def setUp(self):
        from events import scheduler
        self.s = scheduler
        self.calls = []
        self.s.JOBS["_test"] = self.s.Job(name="_test", label="test", func=lambda: self.calls.append(1) or "fait", every=timedelta(minutes=10))

    def tearDown(self):
        self.s.JOBS.pop("_test", None)

    def test_due_runs_once_then_waits(self):
        from events.models import ScheduledJob
        self.assertTrue(self.s.run_job("_test")[0])
        self.assertFalse(self.s.run_job("_test")[0])          # pas encore l'heure
        j = ScheduledJob.objects.get(name="_test")
        self.assertTrue(j.last_ok)
        self.assertEqual(j.last_result, "fait")
        self.assertEqual(j.runs, 1)
        later = timezone.now() + timedelta(minutes=11)
        self.assertTrue(self.s.run_job("_test", now=later)[0])
        self.assertEqual(len(self.calls), 2)

    def test_running_job_is_not_started_twice(self):
        from events.models import ScheduledJob
        self.s.sync()
        ScheduledJob.objects.filter(name="_test").update(running_since=timezone.now())
        self.assertFalse(self.s.run_job("_test", force=True)[0])
        ScheduledJob.objects.filter(name="_test").update(running_since=timezone.now() - timedelta(hours=1))
        self.assertTrue(self.s.run_job("_test", force=True)[0])   # verrou périmé : on reprend

    def test_error_is_recorded_and_next_job_runs(self):
        from events.models import ScheduledJob
        def boom():
            raise ValueError("oups")
        self.s.JOBS["_test"].func = boom
        self.assertTrue(self.s.run_job("_test")[0])
        j = ScheduledJob.objects.get(name="_test")
        self.assertFalse(j.last_ok)
        self.assertIn("oups", j.last_result)
        self.assertIsNone(j.running_since)

    def test_disabled_job_does_not_run(self):
        from events.models import ScheduledJob
        self.s.sync()
        ScheduledJob.objects.filter(name="_test").update(enabled=False)
        self.assertFalse(self.s.run_job("_test")[0])

    def test_daily_job_next_run(self):
        from datetime import time as t
        j = self.s.Job(name="x", label="x", func=lambda: None, at=t(3, 10))
        nxt = timezone.localtime(j.next_after(timezone.now()))
        self.assertEqual((nxt.hour, nxt.minute), (3, 10))
        self.assertGreater(nxt, timezone.now())

    def test_request_triggers_tick(self):
        from django.core.cache import cache
        cache.delete("miel-scheduler-tick")
        with self.settings(SCHEDULER_ON_REQUEST=True):
            for name in list(self.s.JOBS):
                if name != "_test":
                    self.s.sync()
            from events.models import ScheduledJob
            ScheduledJob.objects.exclude(name="_test").update(enabled=False)
            self.client.get("/connexion/")
            self.client.get("/connexion/")  # 2e visite dans la minute : pas de 2e vérification
        self.assertEqual(len(self.calls), 1)

    def test_run_tasks_command(self):
        from io import StringIO
        from django.core.management import call_command
        from events.models import ScheduledJob
        out = StringIO()
        call_command("run_tasks", "--alerter", stdout=out)
        self.assertIn("Alerter", out.getvalue())
        self.assertEqual(ScheduledJob.objects.get(name="alerter").runs, 1)


class OwnerNotificationTests(TestCase):
    """L'organisateur reçoit ses alertes dans Miel (cloche) et sur son Telegram personnel."""

    def setUp(self):
        from unittest import mock
        self.mock = mock
        self.u = User.objects.create_user("org", email="org@example.com", password="x-pass-123")
        self.ev = Event.objects.create(owner=self.u, type="anniversaire", title={"fr": "Fête"})
        self.client.force_login(self.u)

    def test_alert_creates_notification_and_api(self):
        from events.services import notify
        with self.mock.patch.object(notify, "send_telegram") as tg:
            notify.notify_owner(self.ev, "Rappel", "Acheter le gâteau")
            tg.assert_not_called()                      # Telegram pas relié
        r = self.client.get("/api/me/notifications/").json()
        self.assertEqual(r["unread"], 1)
        self.assertEqual(r["items"][0]["title"], "Rappel")
        self.assertIn(self.ev.slug, r["items"][0]["url"])
        r = self.client.post("/api/me/notifications/", data={"read": "all"}, content_type="application/json").json()
        self.assertEqual(r["unread"], 0)

    def test_notifications_are_private(self):
        from events.services import notify
        notify.notify_owner(self.ev, "Rappel", "x")
        other = User.objects.create_user("autre", password="x-pass-123")
        self.client.force_login(other)
        self.assertEqual(self.client.get("/api/me/notifications/").json()["unread"], 0)

    def test_link_owner_telegram(self):
        from events.models import UserSettings
        from events.services import notify, telegram_link
        with override_settings(TELEGRAM_BOT_USERNAME="MielProdBOT"), self.mock.patch("events.services.telegram_link.cfg", lambda k: "MielProdBOT" if k == "TELEGRAM_BOT_USERNAME" else ""):
            link = self.client.get("/api/me/telegram/").json()["link"]
        self.assertIn("t.me/MielProdBOT?start=u_", link)
        token = link.split("start=u_")[1]
        with self.mock.patch.object(telegram_link, "api") as api:
            telegram_link.handle_update({"message": {"chat": {"id": 4242, "type": "private"}, "text": "/start u_" + token}})
            api.assert_called()
        st = UserSettings.objects.get(user=self.u)
        self.assertEqual(st.telegram_chat_id, "4242")
        self.assertNotEqual(st.telegram_link_token, token)     # lien à usage unique
        self.u.refresh_from_db()
        with self.mock.patch.object(notify, "send_telegram", return_value=True) as tg:
            notify.notify_owner(self.ev, "Rappel", "Acheter le gâteau")
            tg.assert_called_once()
            self.assertEqual(tg.call_args[0][0], "4242")
        with self.mock.patch.object(telegram_link, "api"):
            telegram_link.handle_update({"message": {"chat": {"id": 4242, "type": "private"}, "text": "/stop"}})
        st.refresh_from_db()
        self.assertEqual(st.telegram_chat_id, "")

    def test_old_link_is_refused(self):
        from events.models import UserSettings
        from events.services import telegram_link
        with self.mock.patch.object(telegram_link, "api") as api:
            telegram_link.handle_update({"message": {"chat": {"id": 1, "type": "private"}, "text": "/start u_" + "a" * 32}})
            self.assertIn("expiré", api.call_args.kwargs["text"])
        self.assertFalse(UserSettings.objects.filter(telegram_chat_id="1").exists())


class TelegramCheckTests(TestCase):
    """Étape Telegram : « Vérifier » relève tout de suite, et dit quand Telegram est injoignable."""

    def setUp(self):
        from unittest import mock
        self.mock = mock
        self.u = User.objects.create_user("tgc", password="x-pass-123")
        self.ev = Event.objects.create(owner=self.u, type="anniversaire", title={"fr": "Fête"})
        self.client.force_login(self.u)
        from django.core.cache import cache
        cache.clear()

    def post_check(self):
        return self.client.post(f"/api/e/{self.ev.slug}/telegram/", data={"check": True}, content_type="application/json").json()

    def test_unreachable_is_reported(self):
        import requests
        from events.services import telegram_link
        with self.mock.patch.object(telegram_link, "cfg", lambda k: "123:abc" if k == "TELEGRAM_BOT_TOKEN" else ""), \
             self.mock.patch("events.views_api.cfg", lambda k: "123:abc" if k == "TELEGRAM_BOT_TOKEN" else ""), \
             self.mock.patch.object(telegram_link.requests, "get", side_effect=requests.ConnectionError("proxy 403")):
            r = self.post_check()
        d = r.get("data", r)
        self.assertIs(d["reachable"], False)
        self.assertEqual(d["channels"], [])

    def test_check_links_group_immediately(self):
        from events.services import telegram_link
        token = self.client.get(f"/api/e/{self.ev.slug}/telegram/").json()
        token = token.get("data", token)["token"]
        upd = {"result": [{"update_id": 7, "message": {"message_id": 1, "chat": {"id": -100, "type": "group", "title": "Famille"}, "text": token}}]}
        ok = self.mock.Mock(ok=True)
        with self.mock.patch.object(telegram_link, "cfg", lambda k: "123:abc" if k == "TELEGRAM_BOT_TOKEN" else ""), \
             self.mock.patch("events.views_api.cfg", lambda k: "123:abc" if k == "TELEGRAM_BOT_TOKEN" else ""), \
             self.mock.patch.object(telegram_link.requests, "get", return_value=ok), \
             self.mock.patch.object(telegram_link, "api", side_effect=lambda m, **k: upd if m == "getUpdates" else {}):
            r = self.post_check()
        d = r.get("data", r)
        self.assertIs(d["reachable"], True)
        self.assertEqual([c["title"] for c in d["channels"]], ["Famille"])


class PublicSiteTests(TestCase):
    """Vitrine publique indexable ; tout le reste (invitations, mur, espace organisateur) caché à Google."""

    def test_landing_and_pages_all_languages(self):
        from events.languages import CODES
        from events.public_content import PAGES
        for lang in CODES:
            r = self.client.get(f"/{lang}/")
            self.assertEqual(r.status_code, 200, lang)
            self.assertNotIn("X-Robots-Tag", r)
            self.assertContains(r, f'hreflang="{lang}"')
            self.assertContains(r, '<meta name="description"')
            for p in PAGES:
                r = self.client.get(f"/{lang}/{p}/")
                self.assertEqual(r.status_code, 200, (lang, p))
        self.assertContains(self.client.get("/fr/mariage/"), "Faire-part de mariage en ligne")
        self.assertContains(self.client.get("/it/"), "Inviti digitali")

    def test_root_redirects_visitors_by_language(self):
        r = self.client.get("/", HTTP_ACCEPT_LANGUAGE="it-IT,it;q=0.9")
        self.assertRedirects(r, "/it/", fetch_redirect_response=False)
        u = User.objects.create_user("pub", password="x-pass-123")
        self.client.force_login(u)
        self.assertEqual(self.client.get("/").status_code, 200)   # l'espace organisateur

    def test_guest_pages_are_noindex(self):
        u = User.objects.create_user("org2", password="x-pass-123")
        ev = Event.objects.create(owner=u, type="mariage", title={"fr": "Amani & Kenji"})
        for url in (f"/e/{ev.slug}/", f"/e/{ev.slug}/mur/", f"/e/{ev.slug}/ecran/", "/connexion/"):
            r = self.client.get(url)
            self.assertEqual(r.get("X-Robots-Tag"), "noindex, nofollow", url)

    def test_robots_and_sitemap(self):
        r = self.client.get("/robots.txt")
        self.assertContains(r, "Sitemap:")
        self.assertNotContains(r, "Disallow: /e/")  # Google doit voir le noindex des invitations
        r = self.client.get("/sitemap.xml")
        self.assertContains(r, "/sw/tarifs/")
        self.assertContains(r, 'hreflang="x-default"')
        self.assertNotContains(r, "/e/")


class AlerterDateTimeTests(TestCase):
    """Échéance avec heure, moments des rappels au choix, retour au calcul automatique."""

    def setUp(self):
        from events.services.defaults import seed_event_defaults
        self.u = User.objects.create_user("dt", email="dt@example.com", password="x-pass-123")
        self.ev = Event.objects.create(owner=self.u, type="mariage", title={"fr": "M"}, services=["carte", "alerter"])
        seed_event_defaults(self.ev)
        self.client.force_login(self.u)
        self.item = self.ev.alerter_items.filter(kind="task").first()

    def patch(self, data):
        r = self.client.patch(f"/api/e/{self.ev.slug}/alerter/{self.item.id}/", data=data, content_type="application/json").json()
        return r.get("data", r)

    def test_datetime_without_event_date(self):
        d = self.patch({"due_at": "2027-03-10T18:30"})
        self.assertEqual(d["due_at"], "2027-03-10T18:30")
        self.assertFalse(d["auto"])
        self.assertTrue(d["can_auto"])

    def test_reminders_fire_at_chosen_times_once(self):
        from datetime import datetime, timedelta
        from unittest import mock
        from events.services import alerter
        self.ev.alerter_items.exclude(id=self.item.id).update(active=False)
        self.patch({"due_at": "2027-03-10T18:30", "reminders": [60, 0, 999]})
        due = timezone.make_aware(datetime(2027, 3, 10, 18, 30))
        with mock.patch.object(alerter, "_send") as send:
            self.assertEqual(alerter.run_for_event(self.ev, now=due - timedelta(hours=2)), 0)
            self.assertEqual(alerter.run_for_event(self.ev, now=due - timedelta(minutes=59)), 1)   # 1 h avant
            self.assertEqual(alerter.run_for_event(self.ev, now=due - timedelta(minutes=30)), 0)   # déjà envoyé
            self.assertEqual(alerter.run_for_event(self.ev, now=due + timedelta(minutes=1)), 1)    # à l'heure
            self.assertEqual(send.call_count, 2)
        self.item.refresh_from_db()
        self.assertEqual(self.item.reminders, [60, 0])                                           # 999 refusé

    def test_back_to_automatic(self):
        self.client.patch(f"/api/e/{self.ev.slug}/", data={"date": "2027-06-12"}, content_type="application/json")
        self.patch({"due_at": "2027-01-02T10:00"})
        d = self.patch({"auto": True})
        self.assertTrue(d["auto"])
        self.assertTrue(d["due_at"].endswith("T09:00"))


class LiveAndMusicTests(TestCase):
    """Direct vidéo : seuls YouTube, Vimeo et Facebook ; montré sur l'écran, le site et le mur ; musique sur l'écran."""

    def test_embed_whitelist(self):
        from events.services.live import live_embed
        self.assertEqual(live_embed("https://www.youtube.com/watch?v=dQw4w9WgXcQ"), "https://www.youtube-nocookie.com/embed/dQw4w9WgXcQ?rel=0&playsinline=1")
        self.assertIn("/embed/dQw4w9WgXcQ", live_embed("https://youtu.be/dQw4w9WgXcQ"))
        self.assertIn("/embed/abcdefghijk", live_embed("https://youtube.com/live/abcdefghijk?si=x"))
        self.assertIn("mute=1", live_embed("https://youtu.be/dQw4w9WgXcQ", autoplay=True, muted=True))
        self.assertEqual(live_embed("https://vimeo.com/123456789"), "https://player.vimeo.com/video/123456789")
        self.assertIn("facebook.com/plugins/video.php", live_embed("https://www.facebook.com/miel/videos/12345/"))
        for bad in ("javascript:alert(1)", "https://evil.example/embed", "https://youtube.com/watch?v=<script>", "https://youtube.com.evil.io/watch?v=dQw4w9WgXcQ", ""):
            self.assertIsNone(live_embed(bad), bad)

    def test_owner_sets_live_and_guests_see_it(self):
        u = User.objects.create_user("lv", password="x-pass-123")
        ev = Event.objects.create(owner=u, type="mariage", offer="mariage_complet", title={"fr": "Fête"}, services=["carte", "mur"])
        self.client.force_login(u)
        r = self.client.patch(f"/api/e/{ev.slug}/", data={"live_url": "https://evil.example/x"}, content_type="application/json")
        self.assertEqual(r.status_code, 400)
        self.client.patch(f"/api/e/{ev.slug}/", data={"live_url": "https://youtu.be/dQw4w9WgXcQ"}, content_type="application/json")
        self.client.logout()
        wall = self.client.get(f"/e/{ev.slug}/mur/")
        self.assertContains(wall, 'id="livePill"')
        self.assertContains(wall, "youtube-nocookie.com/embed/dQw4w9WgXcQ")
        screen = self.client.get(f"/e/{ev.slug}/ecran/")
        self.assertContains(screen, 'id="liveBtn"')
        self.assertNotContains(screen, 'id="livePill"')
        self.assertContains(screen, "autoplay=1")

    def test_screen_music_button(self):
        from events.models import Song
        u = User.objects.create_user("mu", password="x-pass-123")
        song = Song.objects.create(title="Notre chanson", youtube_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ")
        ev = Event.objects.create(owner=u, type="mariage", offer="mariage_complet", title={"fr": "Fête"}, services=["mur"], song=song)
        r = self.client.get(f"/e/{ev.slug}/ecran/")
        self.assertContains(r, 'id="songBtn"')
        self.assertContains(r, 'id="songYt"')


class OfferTests(TestCase):
    """Essai 5 jours / 5 personnes, avertissements, lecture seule, forfaits -20 %, petits plus (sans paiement en ligne)."""

    def setUp(self):
        self.u = User.objects.create_user("of", "of@x.co", "pw-12345678")
        self.ev = Event.objects.create(owner=self.u, type="mariage", title={"fr": "Essai"}, services=["carte", "mur", "tables"])
        self.client.force_login(self.u)

    def rsvp(self, name, companions=()):
        return self.client.post(f"/api/p/{self.ev.slug}/rsvp/", data=json.dumps({"first_name": name, "attending": True, "companions": list(companions)}), content_type="application/json")

    def titles(self):
        from events.models import Notification
        return list(Notification.objects.filter(event=self.ev).values_list("title", flat=True))

    def test_new_event_is_a_5_day_trial(self):
        from events.services import offers
        self.assertEqual(self.ev.offer, "essai")
        self.assertAlmostEqual((self.ev.trial_ends_at - timezone.now()).total_seconds(), 5 * 86400, delta=60)
        st = self.client.get(f"/api/e/{self.ev.slug}/offre/").json()
        self.assertEqual((st["people_limit"], st["people_used"], st["discount"]), (5, 0, 20))
        essentiel = next(p for p in st["plans"] if p["key"] == "mariage_essentiel")
        self.assertEqual((essentiel["base"], essentiel["price"]), (4900, 3920))
        self.assertEqual(st["plans"][0]["key"], "mariage_essentiel")  # mariage : forfaits mariage en premier
        self.assertFalse(offers.allows(self.ev, "ecran"))

    def test_people_limit_and_warnings(self):
        self.assertEqual(self.rsvp("A", ["B", "C"]).status_code, 201)
        self.assertEqual(self.rsvp("D").status_code, 201)            # 4/5 : presque complet
        self.assertIn("⚠️ Presque complet", self.titles())
        self.assertEqual(self.rsvp("E", ["F"]).status_code, 403)      # 6 personnes : refusé
        self.assertIn("⚠️ Un invité n'a pas pu répondre", self.titles())
        self.assertEqual(self.rsvp("E").status_code, 201)            # 5/5 : complet
        self.assertIn("⚠️ Ton événement est complet", self.titles())
        self.assertEqual(self.rsvp("G").status_code, 403)
        n = len(self.titles())
        self.assertEqual(self.rsvp("H").status_code, 403)
        self.assertEqual(len(self.titles()), n)                      # pas de doublon le même jour
        self.client.post(f"/api/p/{self.ev.slug}/rsvp/", data=json.dumps({"first_name": "Non", "attending": False}), content_type="application/json")

    @override_settings(MIEL_DEMO_PAYMENTS=True)
    def test_extra_guests_then_plan(self):
        for n in "ABCDE":
            self.rsvp(n)
        r = self.client.post(f"/api/e/{self.ev.slug}/offre/acheter/", data=json.dumps({"kind": "extra:plus10"}), content_type="application/json")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json()["offer"]["people_limit"], 15)
        self.assertEqual(self.rsvp("F").status_code, 201)
        self.assertTrue(any("Choisis ton forfait" in t for t in Notification.objects.filter(event=self.ev).values_list("text", flat=True)))
        r = self.client.post(f"/api/e/{self.ev.slug}/offre/acheter/", data=json.dumps({"kind": "plan:mariage_complet"}), content_type="application/json")
        p = Purchase.objects.get(kind="plan:mariage_complet")
        self.assertEqual((p.amount_cents, p.discount, p.status), (9520, 20, "paid"))
        self.ev.refresh_from_db()
        self.assertEqual(self.ev.offer, "mariage_complet")
        self.assertEqual(self.client.get(f"/e/{self.ev.slug}/ecran/").status_code, 200)
        # on ne redescend pas de forfait
        r = self.client.post(f"/api/e/{self.ev.slug}/offre/acheter/", data=json.dumps({"kind": "plan:fete"}), content_type="application/json")
        self.assertEqual(r.status_code, 400)

    @override_settings(MIEL_DEMO_PAYMENTS=False)
    def test_end_of_trial_is_read_only_and_nothing_deleted(self):
        from events.services import offers
        self.rsvp("A")
        self.ev.trial_ends_at = timezone.now() - timedelta(minutes=1)
        self.ev.save()
        r = self.client.patch(f"/api/e/{self.ev.slug}/", data={"budget": 100}, content_type="application/json")
        self.assertEqual((r.status_code, r.json()["code"]), (402, "read_only"))
        self.assertEqual(self.client.get(f"/api/e/{self.ev.slug}/").status_code, 200)
        self.assertEqual(self.ev.guests.count(), 1)
        self.assertEqual(self.rsvp("B").status_code, 403)
        # sans paiement en ligne : la demande reste en attente, l'admin la marque payée
        r = self.client.post(f"/api/e/{self.ev.slug}/offre/acheter/", data=json.dumps({"kind": "extra:extend"}), content_type="application/json")
        self.assertEqual(r.json()["purchase"]["status"], "pending")
        self.assertTrue(offers.read_only(Event.objects.get(pk=self.ev.pk)))
        offers.mark_paid(Purchase.objects.get(kind="extra:extend"))
        self.ev.refresh_from_db()
        self.assertFalse(offers.read_only(self.ev))
        self.assertGreater(self.ev.trial_ends_at, timezone.now() + timedelta(days=4))
        self.assertEqual(self.client.patch(f"/api/e/{self.ev.slug}/", data={"budget": 100}, content_type="application/json").status_code, 200)

    def test_time_warnings_once_each(self):
        from events.services import offers
        now = self.ev.trial_ends_at
        self.assertTrue(offers.check_time(self.ev, now - timedelta(hours=40)))
        self.assertFalse(offers.check_time(self.ev, now - timedelta(hours=39)))
        self.assertTrue(offers.check_time(self.ev, now - timedelta(hours=10)))
        self.assertTrue(offers.check_time(self.ev, now + timedelta(minutes=1)))
        self.assertEqual(self.titles()[::-1], ["⚠️ Plus que 2 jours d'essai", "⚠️ Dernier jour d'essai", "⚠️ Ton essai est terminé"])

    def test_premium_features_locked_during_trial(self):
        self.assertEqual(self.client.get(f"/e/{self.ev.slug}/ecran/").status_code, 402)
        self.assertEqual(self.client.get(f"/app/e/{self.ev.slug}/plan.pdf").status_code, 402)
        r = self.client.patch(f"/api/e/{self.ev.slug}/", data={"card_template": "luxe"}, content_type="application/json")
        self.assertEqual((r.status_code, r.json()["code"]), (402, "locked"))
        r = self.client.patch(f"/api/e/{self.ev.slug}/", data={"live_url": "https://youtu.be/dQw4w9WgXcQ"}, content_type="application/json")
        self.assertEqual(r.status_code, 402)
        self.assertEqual(self.client.patch(f"/api/e/{self.ev.slug}/", data={"card_template": "moderne"}, content_type="application/json").status_code, 200)


class ProAndAcademyTests(TestCase):
    """Miel Pro (19/39 certifiés, 39/69 sinon, quota d'événements actifs, logo, accès client) et Miel Academy."""

    def setUp(self):
        self.u = User.objects.create_user("wp", "wp@x.co", "pw-12345678", first_name="Aïcha", last_name="Koné")
        self.client.force_login(self.u)

    def pass_all(self):
        from events.academy_content import MODULES
        for mod in MODULES:
            r = self.client.post(f"/academie/{mod['key']}/", {"action": "quiz", **{f"q{i}": q["ok"] for i, q in enumerate(mod["quiz"])}})
            self.assertContains(r, "Réussi : 100 %")

    @override_settings(MIEL_DEMO_PAYMENTS=False)
    def test_pro_request_pending_then_admin_activates(self):
        from events.models import ProAccount
        from events.services import pro
        self.client.post("/app/pro/formule/", {"plan": "pro5", "billing": "month", "company": "Kone Events"})
        acc = ProAccount.objects.get(user=self.u)
        self.assertEqual((acc.status, acc.price_cents, acc.certified_price), ("pending", 3900, False))
        self.assertFalse(pro.is_pro(self.u))
        pro.activate(acc)
        self.assertTrue(pro.is_pro(self.u))
        # annuel = 10 mois
        self.client.post("/app/pro/formule/", {"plan": "pro12", "billing": "year"})
        acc.refresh_from_db()
        self.assertEqual(acc.price_cents, 69000)

    @override_settings(MIEL_DEMO_PAYMENTS=True)
    def test_quota_counts_active_events_and_new_events_are_pro(self):
        from events.services import pro
        self.client.post("/app/pro/formule/", {"plan": "pro5", "billing": "month"})
        for i in range(6):
            self.client.post("/app/nouveau/", {"type": "anniversaire", "title": f"Fête {i}"})
            Event.objects.filter(owner=self.u).update(created_at=timezone.now() - timedelta(minutes=5))
        offers_ = list(Event.objects.filter(owner=self.u).order_by("id").values_list("offer", flat=True))
        self.assertEqual(offers_, ["pro"] * 5 + ["essai"])
        # un événement passé libère sa place
        first = Event.objects.filter(owner=self.u, offer="pro").first()
        Event.objects.filter(pk=first.pk).update(date=timezone.localdate() - timedelta(days=3))
        self.assertEqual(pro.room_left(self.u), 1)
        last = Event.objects.filter(owner=self.u, offer="essai").get()
        self.client.post(f"/app/pro/rattacher/{last.slug}/")
        last.refresh_from_db()
        self.assertEqual(last.offer, "pro")
        self.assertEqual(self.client.get(f"/e/{last.slug}/ecran/").status_code, 200)

    @override_settings(MIEL_DEMO_PAYMENTS=True)
    def test_brand_and_client_access(self):
        self.client.post("/app/pro/formule/", {"plan": "pro5", "billing": "month"})
        self.client.post("/app/pro/marque/", {"company": "Kone Events"})
        self.client.post("/app/nouveau/", {"type": "mariage", "title": "Mariage client"})
        ev = Event.objects.get(owner=self.u)
        self.assertContains(self.client.get(f"/e/{ev.slug}/mur/") if "mur" in ev.services else self.client.get(f"/e/{ev.slug}/rsvp/"), "Kone Events")
        self.client.post(f"/app/pro/client/{ev.slug}/")
        ev.refresh_from_db()
        self.client.logout()
        r = self.client.get(f"/client/{ev.client_token}/")
        self.assertContains(r, "Mariage client")
        self.assertContains(r, "lecture seule")
        self.assertEqual(self.client.get("/client/mauvais-jeton-123/").status_code, 404)

    def test_pro_stopped_means_read_only(self):
        from events.models import ProAccount
        ProAccount.objects.create(user=self.u, status="active", active_until=timezone.localdate() - timedelta(days=1))
        ev = Event.objects.create(owner=self.u, type="mariage", title={"fr": "X"}, offer="pro")
        r = self.client.patch(f"/api/e/{ev.slug}/", data={"budget": 10}, content_type="application/json")
        self.assertEqual(r.status_code, 402)

    @override_settings(MIEL_DEMO_PAYMENTS=False)
    def test_academy_price_access_and_certificate(self):
        from events.models import AcademyEnrollment
        from events.services import pro
        from datetime import date
        self.assertEqual(pro.academy_price(date(2027, 3, 25)), 3900)
        self.assertEqual(pro.academy_price(date(2027, 3, 26)), 7900)
        self.client.post("/academie/inscription/")
        enr = AcademyEnrollment.objects.get(user=self.u)
        self.assertEqual(enr.status, "pending")
        self.assertRedirects(self.client.get("/academie/decouvrir/"), "/academie/")
        pro.mark_enrollment_paid(enr)
        # quiz raté (2/5 = 40 %), puis réussi
        r = self.client.post("/academie/decouvrir/", {"action": "quiz", "q0": 1, "q1": 1, "q2": 0, "q3": 2, "q4": 0})
        self.assertContains(r, "Score : 40 %")
        self.assertIsNone(pro.certificate(self.u))
        self.pass_all()
        cert = pro.certificate(self.u)
        self.assertEqual(cert.name, "Aïcha Koné")
        self.assertEqual((cert.expires_at - cert.issued_at).days // 365, 2)
        pdf = self.client.get("/academie/certificat.pdf")
        self.assertEqual(pdf["Content-Type"], "application/pdf")
        self.assertContains(self.client.get(f"/certificat/{cert.number}/"), "Partenaire Miel certifié")
        self.assertContains(self.client.get(f"/certificat/{cert.number}/"), "pas un diplôme")
        # prix partenaire certifié
        self.client.post("/app/pro/formule/", {"plan": "pro5", "billing": "month"})
        self.assertEqual(self.u.miel_pro.price_cents, 1900)
        self.assertTrue(self.u.miel_pro.certified_price)


class ScreenQrAndAlerterTests(TestCase):
    """Vidéo plein écran avec QR à la demande, QR codes à imprimer, tâches Alerter retirées puis remises."""

    def setUp(self):
        self.u = User.objects.create_user("qr", password="x-pass-123")
        self.ev = Event.objects.create(owner=self.u, type="mariage", offer="mariage_complet", title={"fr": "Awa & Daniel"},
                                       services=["mur", "alerter"], live_url="https://youtu.be/dQw4w9WgXcQ")
        self.client.force_login(self.u)

    def test_screen_fullscreen_controls(self):
        r = self.client.get(f"/e/{self.ev.slug}/ecran/")
        self.assertContains(r, 'id="liveMax"')
        self.assertContains(r, 'id="qrTog"')
        self.assertContains(r, "fs=0")
        self.assertNotContains(r, "allowfullscreen")

    def test_qr_png_and_pdf(self):
        r = self.client.get(f"/app/e/{self.ev.slug}/qr-mur.png")
        self.assertEqual(r["Content-Type"], "image/png")
        self.assertIn("attachment", r["Content-Disposition"])
        r = self.client.get(f"/app/e/{self.ev.slug}/qr-invitation.pdf")
        self.assertEqual(r["Content-Type"], "application/pdf")
        self.assertTrue(b"".join(r.streaming_content).startswith(b"%PDF"))
        # pendant l'essai : PNG libre, PDF à imprimer verrouillé
        Event.objects.filter(pk=self.ev.pk).update(offer="essai")
        self.assertEqual(self.client.get(f"/app/e/{self.ev.slug}/qr-mur.png").status_code, 200)
        self.assertEqual(self.client.get(f"/app/e/{self.ev.slug}/qr-mur.pdf").status_code, 402)
        self.assertEqual(self.client.get(f"/app/e/{self.ev.slug}/qr-autre.png").status_code, 404)
        self.client.logout()
        self.assertEqual(self.client.get(f"/app/e/{self.ev.slug}/qr-mur.png").status_code, 302)

    def test_alerter_remove_and_restore(self):
        from events.models import AlerterItem
        from events.services.alerter import run_for_event
        it = AlerterItem.objects.create(event=self.ev, title="Confirmer le traiteur", kind="task",
                                        due_at=timezone.now() + timedelta(minutes=30), reminders=[60, 0])
        self.client.patch(f"/api/e/{self.ev.slug}/alerter/{it.id}/", data={"active": False}, content_type="application/json")
        it.refresh_from_db()
        self.assertFalse(it.active)
        self.assertEqual(run_for_event(self.ev), 0)
        self.client.patch(f"/api/e/{self.ev.slug}/alerter/{it.id}/", data={"active": True}, content_type="application/json")
        it.refresh_from_db()
        self.assertTrue(it.active)


class AcademyAndProTranslationTests(TestCase):
    """v1.16.0 : Academy, Miel Pro, certificat et avertissements d'offre dans la langue de l'interface."""

    LANGS = ("en", "it", "ln", "zh", "sw", "ja", "es", "pt")

    def test_academy_translations_match_the_french_structure(self):
        import importlib
        from events.academy_content import MODULES
        for lang in self.LANGS:
            tr = importlib.import_module(f"events.academy_lang.{lang}").M
            for m in MODULES:
                t = tr[m["key"]]
                self.assertTrue(t["title"] and t["exercise"], (lang, m["key"]))
                self.assertEqual(len(t["text"]), len(m["text"]), (lang, m["key"]))
                self.assertEqual(len(t["quiz"]), len(m["quiz"]), (lang, m["key"]))
                for q, tq in zip(m["quiz"], t["quiz"]):
                    self.assertEqual(len(tq["a"]), len(q["a"]), (lang, m["key"], tq["q"]))

    def test_module_page_follows_interface_language_and_grades_the_same(self):
        from events.academy_content import MODULES
        from events.models import AcademyEnrollment, UserSettings
        u = User.objects.create_user("ja-pro", "ja@x.co", "pw-12345678")
        UserSettings.objects.create(user=u, ui_lang="ja")
        AcademyEnrollment.objects.create(user=u, price_cents=3900, status="paid")
        self.client.force_login(u)
        m = MODULES[0]
        r = self.client.get(f"/academie/{m['key']}/")
        self.assertContains(r, "Miel とアシスタントを知る")
        self.assertNotContains(r, m["text"][0])
        r = self.client.post(f"/academie/{m['key']}/", {"action": "quiz", **{f"q{i}": q["ok"] for i, q in enumerate(m["quiz"])}})
        self.assertContains(r, "Réussi : 100 %")  # traduit dans le navigateur par le catalogue
        self.assertContains(self.client.get("/academie/"), "招待状、出欠、アクセシビリティ")

    def test_new_interface_texts_exist_in_every_language(self):
        from events.ui_catalog import UI
        from events.ui_lang import ja, sw, zh
        for key in ("Valider mes réponses", "🎓 M'inscrire à Miel Academy", "Demander Miel Pro", "Réservations de cadeaux"):
            self.assertTrue(all(UI[key]), key)
            for d in (zh.T, sw.T, ja.T):
                self.assertTrue(d.get(key), key)

    def test_certificate_pdf_in_chinese_and_japanese(self):
        from datetime import date
        from events.models import Certificate
        from events.services.certificate_pdf import render_certificate
        u = User.objects.create_user("cert", "c@x.co", "pw-12345678")
        cert = Certificate.objects.create(user=u, number="MIEL-2026-ABC123", name="王小明", issued_at=date(2026, 12, 1), expires_at=date(2028, 12, 1))
        for lang in ("zh", "ja", "fr", "en"):
            pdf = render_certificate(cert, "https://www.miel.events/certificat/MIEL-2026-ABC123/", lang).read()
            self.assertTrue(pdf.startswith(b"%PDF"), lang)

    def test_offer_warning_in_owner_language(self):
        from events.models import UserSettings
        from events.services import offers
        u = User.objects.create_user("en-owner", "en@x.co", "pw-12345678")
        UserSettings.objects.create(user=u, ui_lang="en")
        e = Event.objects.create(owner=u, title={"fr": "Fête"}, slug="fete-en", offer="essai", trial_ends_at=timezone.now() - timedelta(hours=1))
        self.assertTrue(offers.check_time(e))
        n = Notification.objects.filter(user=u).latest("id")
        self.assertEqual(n.title, "⚠️ Your trial is over")
        self.assertIn("Paid only once, no subscription.", n.text)
        for key, t in offers.MSG.items():
            self.assertEqual(set(t), {"fr", *self.LANGS}, key)


class BrevoAndBucketTests(TestCase):
    """v1.17.0 : e-mails par l'API Brevo (le SMTP est bloqué sur Railway Hobby) et fichiers dans un bucket S3."""

    @override_settings(BREVO_API_KEY="xkeysib-test", DEFAULT_FROM_EMAIL="MielEvents <no-reply@miel.events>",
                       EMAIL_BACKEND="events.mail.ConfigEmailBackend")
    def test_mail_goes_through_brevo_api_when_key_is_set(self):
        from unittest import mock

        from django.core.mail import send_mail
        sent = {}

        import requests

        def fake(self, method, url, **kw):
            sent.update(url=url, headers=kw.get("headers"), data=json.loads(kw.get("data")))
            r = requests.Response()
            r.status_code, r._content, r.encoding, r.url = 201, b'{"messageId": "<1@brevo>"}', "utf-8", url
            r.headers["Content-Type"] = "application/json"
            r.request = requests.Request(method, url).prepare()
            return r

        with mock.patch("requests.Session.request", fake):
            n = send_mail("Bienvenue", "Texte", None, ["ami@exemple.com"])
        self.assertEqual(n, 1)
        self.assertIn("api.brevo.com", sent["url"])
        self.assertEqual(sent["headers"]["api-key"], "xkeysib-test")
        self.assertEqual(sent["data"]["sender"], {"email": "no-reply@miel.events", "name": "MielEvents"})
        self.assertEqual(sent["data"]["to"], [{"email": "ami@exemple.com"}])

    def test_bucket_storage_signs_private_urls(self):
        from storages.backends.s3 import S3Storage
        st = S3Storage(bucket_name="miel-media", endpoint_url="https://t3.storageapi.dev", access_key="AK", secret_key="SK",
                       region_name="auto", addressing_style="virtual", signature_version="s3v4", querystring_auth=True,
                       querystring_expire=3600, default_acl=None, file_overwrite=False)
        url = st.url("wall/photo.jpg")
        self.assertTrue(url.startswith("https://miel-media.t3.storageapi.dev/wall/photo.jpg?"), url)
        self.assertIn("X-Amz-Signature=", url)


class OffersCoherenceTests(TestCase):
    """v1.18.0 : Mariage Prestige retiré de la vente ; la page Tarifs ne promet que ce qui existe."""

    def test_prestige_not_for_sale_and_not_on_pricing_page(self):
        from events import public_content
        from events.services import offers
        self.assertNotIn("mariage_prestige", offers.BUYABLE)
        self.assertNotIn("mariage_prestige", offers.SUGGESTED["mariage"])
        for code in ("FR", "EN", "IT", "LN", "ZH", "SW", "JA"):
            d = getattr(public_content, code, None)
            if not d:
                continue
            text = repr(d["tarifs"]) + repr(d["pro"]["features"])
            self.assertNotIn("219", text, code)
            self.assertNotIn("Prestige", text, code)


class PlansByTypeTests(TestCase):
    """v1.19.0 : forfaits selon le type d'événement ; placement automatique et délégués réservés aux forfaits supérieurs."""

    def setUp(self):
        self.u = User.objects.create_user("orga", "o@x.co", "pw-12345678")
        self.client.force_login(self.u)

    def ev(self, type_, offer):
        return Event.objects.create(owner=self.u, type=type_, offer=offer, title={"fr": "Test"}, slug=f"t-{type_}-{offer}",
                                    trial_ends_at=timezone.now() + timedelta(days=3), languages=["fr"])

    def test_wedding_can_only_buy_wedding_plans(self):
        from events.services import offers
        e = self.ev("mariage", "essai")
        self.assertFalse(offers.can_buy(e, "plan:grande_fete"))
        self.assertFalse(offers.can_buy(e, "plan:fete"))
        self.assertTrue(offers.can_buy(e, "plan:mariage_essentiel"))
        self.assertEqual([p["key"] for p in offers.status(e)["plans"]], ["mariage_essentiel", "mariage_complet"])
        party = self.ev("anniversaire", "essai")
        self.assertFalse(offers.can_buy(party, "plan:mariage_complet"))
        self.assertTrue(offers.can_buy(party, "plan:grande_fete"))
        self.assertEqual([p["key"] for p in offers.status(self.ev("entreprise", "essai"))["plans"]], ["entreprise"])

    def test_type_locked_after_purchase(self):
        e = self.ev("mariage", "mariage_essentiel")
        r = self.client.patch(f"/api/e/{e.slug}/", json.dumps({"type": "anniversaire"}), content_type="application/json")
        self.assertEqual(r.status_code, 400)
        e.refresh_from_db()
        self.assertEqual(e.type, "mariage")

    def test_auto_seating_and_delegates_need_complete(self):
        ess = self.ev("mariage", "mariage_essentiel")
        r = self.client.post(f"/api/e/{ess.slug}/tables/auto/", "{}", content_type="application/json")
        self.assertEqual((r.status_code, r.json()["feature"]), (402, "placement_auto"))
        r = self.client.post(f"/api/e/{ess.slug}/roles/", json.dumps({"name": "Traiteur"}), content_type="application/json")
        self.assertEqual((r.status_code, r.json()["feature"]), (402, "delegues"))
        comp = self.ev("mariage", "mariage_complet")
        self.assertEqual(self.client.post(f"/api/e/{comp.slug}/tables/auto/", "{}", content_type="application/json").status_code, 200)
        self.assertEqual(self.client.post(f"/api/e/{comp.slug}/roles/", json.dumps({"name": "Traiteur"}), content_type="application/json").status_code, 200)



class SpanishPortugueseAndLogoTests(TestCase):
    """v1.20.0 : espagnol et portugais (invités + site public), logo et icônes."""

    def test_public_pages_in_spanish_and_portuguese(self):
        r = self.client.get("/es/")
        self.assertContains(r, "Invitaciones online, en el idioma de cada invitado")
        self.assertContains(self.client.get("/pt/tarifs/"), "Casamento Completo")
        self.assertContains(r, 'hreflang="pt"')
        self.assertContains(r, "logo-miel-1024.png")  # logo déclaré à Google
        self.assertContains(r, "favicon-48.png")
        self.assertNotContains(r, '"highPrice": "219"')

    def test_guest_strings_translated(self):
        from events.i18n_catalog import CATALOG
        from events.management.commands.build_translations import extract
        for lang in ("es", "pt"):
            missing = [s for s in extract() if not CATALOG[lang].get(s)]
            self.assertEqual(missing, [], lang)

    def test_organizer_interface_in_all_languages(self):
        from events.languages import CODES
        from events.ui_catalog import UI
        from events.ui_i18n import UI_LANGS, ui
        self.assertEqual(set(UI_LANGS), set(CODES))
        from events.ui_lang import es, pt
        self.assertEqual(set(es.T), set(UI))
        self.assertEqual(set(pt.T), set(UI))
        self.assertEqual(ui("📊 Panneau", "es"), "📊 Panel")
        self.assertEqual(ui("Invités arrivés", "pt"), "Convidados que chegaram")


class CoherentLanguagesTests(TestCase):
    """v1.21.0 : espagnol et portugais partout (Academy, aide, e-mails, notifications, erreurs des invités)."""

    def test_academy_es_pt_same_shape(self):
        from events.academy_content import MODULES, modules_for
        for lang in ("es", "pt"):
            mods = modules_for(lang)
            self.assertEqual([m["key"] for m in mods], [m["key"] for m in MODULES])
            for m, fr in zip(mods, MODULES):
                self.assertEqual(len(m["quiz"]), len(fr["quiz"]), (lang, m["key"]))
                for q, qf in zip(m["quiz"], fr["quiz"]):
                    self.assertEqual(len(q["a"]), len(qf["a"]))
                    self.assertEqual(q["ok"], qf["ok"])
                self.assertNotEqual(m["title"], fr["title"])

    def test_help_answers_es_pt(self):
        from events.help_kb import ENTRIES
        from events.models import HelpEntry
        from events.services import help as H
        H.load_builtin(update=True)
        for d in ENTRIES:
            e = HelpEntry.objects.get(key=d["key"])
            for lang in ("es", "pt"):
                self.assertTrue(e.question.get(lang) and e.answer.get(lang), (d["key"], lang))
                for a in e.actions:
                    if isinstance(a.get("label"), dict):
                        self.assertIn(lang, a["label"], d["key"])
        best, score, alts = H.search("¿Cuánto cuesta Miel?", "es")
        self.assertEqual(best.key if best else None, "price")
        best, score, alts = H.search("Esqueci minha senha", "pt")
        self.assertEqual(best.key if best else None, "password-forgot")

    def test_server_messages_es_pt(self):
        from events.services import alerter, certificate_pdf, pro, telegram_link, verify
        for key in alerter.MSG:
            self.assertIn("es", alerter.MSG[key], key)
            self.assertIn("pt", alerter.MSG[key], key)
        for key in pro._MSG:
            self.assertEqual({"es", "pt"} <= set(pro._MSG[key]), True, key)
        for mod in (certificate_pdf.TEXTS, verify.TEXTS, telegram_link.OWNER_LINKED, telegram_link.OWNER_STOPPED):
            self.assertIn("es", mod)
            self.assertIn("pt", mod)

    def test_password_reset_email_in_portuguese(self):
        from django.core import mail
        User.objects.create_user("pt-user", "pt@x.co", "pw-12345678")
        self.client.cookies["miel_ui"] = "pt"
        self.client.post("/mot-de-passe-oublie/", {"email": "pt@x.co"})
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Redefina sua senha", mail.outbox[0].subject)
        self.assertIn("Você pediu para redefinir", mail.outbox[0].body)

    def test_guest_errors_in_guest_language(self):
        u = User.objects.create_user("org-es", "o@x.co", "pw-12345678")
        e = Event.objects.create(owner=u, title={"fr": "Fête"}, slug="fete-es", languages=["fr", "es", "pt"])
        r = self.client.post(f"/api/p/{e.slug}/rsvp/", json.dumps({"first_name": "", "lang": "es"}), content_type="application/json")
        self.assertEqual(r.json()["error"], "El nombre es obligatorio")
        self.client.cookies["miel_lang"] = "pt"
        r = self.client.post(f"/api/p/{e.slug}/rsvp/", json.dumps({"first_name": ""}), content_type="application/json")
        self.assertEqual(r.json()["error"], "O nome é obrigatório")
        self.client.cookies["miel_lang"] = "ja"  # langue absente de l'événement : première langue
        r = self.client.post(f"/api/p/{e.slug}/rsvp/", json.dumps({"first_name": ""}), content_type="application/json")
        self.assertEqual(r.json()["error"], "Le prénom est obligatoire")

    def test_favicon_and_manifest(self):
        self.assertEqual(self.client.get("/favicon.ico").status_code, 301)
        m = self.client.get("/site.webmanifest").json()
        self.assertEqual(m["name"], "Miel")
        self.assertEqual(len(m["icons"]), 2)
