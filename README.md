# Miel v2

Plateforme de gestion d'événements (mariages, anniversaires, baptêmes, dîners, événements d'entreprise),
pilotée par un assistant à messages fixes.

**Fonctionnalités**
- **Assistant (bot) organisateur** qui remplace la barre latérale « Wedding Control ». Il gère la pause, la reprise exacte et un menu pour revenir sur une étape.
- **Textes personnalisés traduits** par l'organisateur, une saisie par langue (FR, EN, IT, LN).
- **Cartes d'invitation** en 3 modèles. La carte en PDF est personnalisée avec le nom de l'invité et un QR code vers le mur des vœux, qui contient le jeton personnel de l'invité.
- **RSVP dynamique** : catégories d'invités, accompagnants, enfants avec tranches d'âge, langues de conversation.
- **Plan de table** :
  - répartition automatique, qui place la table d'honneur et la table des enfants (avec une place pour la personne qui surveille) et regroupe les invités par langue ;
  - éditeur responsive : toucher-toucher, appui long + glisser, « Déplacer vers… », annulation, deux tables côte à côte ;
  - export PDF.
- **Mur des vœux** : réactions emoji (une par personne), photos et vidéos envoyées vers Telegram.
- **Écran géant** (TV ou projecteur).
- **Moments forts** synchronisés en temps réel : compte à rebours, puis photo révélée ou message surprise.
- **Y aller** : position en direct sur le téléphone de l'invité (jamais envoyée), ligne droite jusqu'au lieu, liens Google Maps, Waze et Plans, détection d'arrivée avec le numéro de table.
- **Arrivées** : compteur en direct dans la barre de l'organisateur, sans alerte à chaque arrivée.
- **Alerter** :
  - checklist de départ selon le type d'événement ;
  - budget avec alertes à 80 % et à 100 % ;
  - paliers de réponses des invités (J-30, J-14, J-7) ;
  - photos manquantes des moments forts ;
  - rôles et contacts dynamiques (e-mail, Telegram, WhatsApp préparé).
- **Liste de cadeaux** : gestion côté organisateur et réservation côté invités.
- **Musique** : catalogue géré dans l'admin, avec boutons « Streamer sur YouTube / Spotify ».
- **Sites de mariage** : deux modèles, « Botanical Editorial » et « Modern Romance ».

Le paiement et les abonnements ne sont pas encore intégrés.

## Démarrer en local

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py build_translations
python manage.py build_ui_i18n
python manage.py seed_demo          # compte « demo » / « demo-miel-2026 »
python manage.py createsuperuser    # pour l'admin (catalogue musical)
uvicorn config.asgi:application --reload
```

Ouvrir http://localhost:8000. En local, sans `REDIS_URL` :
- le temps réel passe par une couche en mémoire (un seul processus) ;
- les tâches Celery s'exécutent immédiatement ;
- les e-mails s'affichent dans la console.

Tests : `python manage.py test events`

## Déployer sur Railway

1. **Créer le projet** à partir de ce dépôt GitHub (branche `main`, déploiement automatique à chaque push).
2. **Ajouter les services** :
   - **PostgreSQL** : dans les variables du service web, `DATABASE_URL=${{Postgres.DATABASE_URL}}`. Sans elle, Django utilise SQLite dans le conteneur, effacé à chaque déploiement.
   - **Bucket** (stockage des photos, logos, MP3) : dans les variables du service web, des références vers `BUCKET`, `ENDPOINT`, `ACCESS_KEY_ID`, `SECRET_ACCESS_KEY` et `REGION` du bucket. Bucket privé : Miel génère des liens signés (24 h, `S3_URL_HOURS`).
   - **Redis** (facultatif) : `REDIS_URL`, pour le temps réel sur plusieurs instances.
3. **Démarrage** : le `Procfile` applique les migrations, compile les traductions et lance uvicorn (HTTP et WebSockets). Laisser la *Start Command* vide.
   *Pre-deploy command* : `python manage.py migrate && python manage.py load_help --update`.
4. **E-mails** : le SMTP est bloqué sur le plan Hobby. Miel envoie par l'API de **Brevo** : `BREVO_API_KEY` (clé qui commence par `xkeysib-`) et `DEFAULT_FROM_EMAIL=MielEvents <no-reply@miel.events>` (domaine authentifié dans Brevo). Ne pas régler `EMAIL_BACKEND`.
5. **Autres variables** : `SECRET_KEY`, `DEBUG=False`, `SITE_URL`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `CONFIG_KEY`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_BOT_USERNAME`, `TELEGRAM_WEBHOOK_SECRET`.
6. **Domaine** : *Settings → Networking → Custom Domain* (`www.miel.events`), CNAME et TXT chez le registraire.
7. **Après le premier déploiement** : créer le superutilisateur, puis admin → Configuration de Miel → « Tester Telegram » (branche le webhook) et « M'envoyer un e-mail de test ».

## Déployer sur PythonAnywhere

PythonAnywhere fait tourner Django en WSGI : pas de WebSocket ni de Celery. Miel s'adapte tout seul :
le temps réel passe par un rafraîchissement toutes les 3 s, et les tâches de fond passent par le planificateur intégré (voir « Tâches de fond »).

1. Console **Bash** :
   ```
   git clone https://github.com/Miel-Einstein/Mielv2.git
   cd Mielv2
   mkvirtualenv miel --python=python3.12
   pip install -r requirements.txt
   cp .env.example .env && nano .env
   ```
   Dans `.env` : `SECRET_KEY`, `DEBUG=False`, `SITE_URL=https://TON_NOM.pythonanywhere.com`,
   `ALLOWED_HOSTS=TON_NOM.pythonanywhere.com`, `CSRF_TRUSTED_ORIGINS=https://TON_NOM.pythonanywhere.com`,
   `MEDIA_ROOT=/home/TON_NOM/Mielv2/media`, laisse `DATABASE_URL` et `REDIS_URL` vides.
2. Puis :
   ```
   python manage.py migrate
   python manage.py build_translations
   python manage.py build_ui_i18n
   python manage.py collectstatic --noinput
   python manage.py createsuperuser
   ```
3. Onglet **Web** → *Add a new web app* → *Manual configuration* → Python 3.12.
   - *Virtualenv* : `/home/TON_NOM/.virtualenvs/miel`
   - *Static files* : `/static/` → `/home/TON_NOM/Mielv2/staticfiles` et `/media/` → `/home/TON_NOM/Mielv2/media`
   - Fichier WSGI (lien dans l'onglet Web) : remplace tout par
     ```python
     import os, sys
     sys.path.insert(0, "/home/TON_NOM/Mielv2")
     os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings"
     from django.core.wsgi import get_wsgi_application
     application = get_wsgi_application()
     ```
   - *Force HTTPS* : activé. Puis **Reload**.
4. Tâches de fond : rien à faire, le planificateur intégré s'en occupe (voir « Tâches de fond »).
5. Mise à jour : `cd ~/Mielv2 && git pull && python manage.py migrate && python manage.py build_ui_i18n && python manage.py collectstatic --noinput`, puis **Reload**.

Telegram : un compte gratuit ne peut joindre que les sites de la liste autorisée de PythonAnywhere.
Si `api.telegram.org` n'y est pas, les envois Telegram échouent ; un compte payant n'a pas cette limite.
Le webhook se branche avec `python manage.py telegram_setup --url https://TON_NOM.pythonanywhere.com`.

## Vitrine publique et référencement (SEO)

- Pages publiques, une adresse par langue : `/fr/`, `/en/`, `/it/`, `/ln/`, `/zh/`, `/sw/`, `/ja/`, et pour chacune
  `mariage/`, `anniversaire/`, `bapteme/`, `diner/`, `entreprise/`, `tarifs/`, `pro/`. Textes dans `events/public_content.py`
  (zh, sw, ja et ln à faire relire). « / » envoie un visiteur vers sa langue, et un organisateur connecté vers son espace.
- Chaque page a son titre, sa description, ses liens `hreflang` vers les autres langues, l'aperçu pour WhatsApp et
  Facebook (`static/miel/og-miel.png`) et des données structurées (application, FAQ).
- `/robots.txt` et `/sitemap.xml` (toutes les pages publiques, dans toutes les langues).
- **Vie privée** : toutes les autres pages (invitations, site, mur, écran, espace organisateur, connexion) envoient
  `X-Robots-Tag: noindex, nofollow` (`events.views_public.NoIndexMiddleware`) : Google ne les montrera jamais.
- Le visiteur choisit la couleur du site (mêmes thèmes que la plateforme), gardée dans son navigateur.
- À la production : ton propre domaine, puis l'inscrire dans Google Search Console et y envoyer `/sitemap.xml`.

## Offres : essai, forfaits, petits plus

Tout est dans `events/services/offers.py` (prix, limites, fonctions premium).

- **Nouvel événement = essai gratuit** : 5 jours, 5 personnes maximum (invité + accompagnants + enfants qui viennent), sans carte.
- **Avertissements ⚠️** (cloche, bulle de l'assistant, e-mail, Telegram) : presque complet, complet, réponse bloquée,
  2 jours avant la fin, dernier jour, essai terminé. Chacun présente aussi les forfaits.
- **Fin de l'essai** : lecture seule (l'API refuse les modifications avec le code `read_only`), rien n'est supprimé.
- **Pendant l'essai** : forfaits à -20 %, fonctions premium visibles mais verrouillées (écran géant, direct vidéo, carte Luxe doré, fichiers à imprimer, placement automatique, délégués de l'Alerter).
- **Forfaits selon le type** (`PLANS_BY_TYPE`) : un mariage ne peut prendre que Mariage Essentiel ou Complet, une entreprise le forfait Entreprise, les autres fêtes Fête ou Grande fête. Le type ne change plus après un achat.
- **Essentiel / Complet** : le placement automatique des tables et les délégués de l'Alerter sont réservés au Complet (et à Grande fête, Entreprise, Pro, Bêta). L'Essentiel garde le plan de table à la main et l'Alerter pour soi.
- **Petits plus** : +10 invitations 2,99 €, prolonger l'essai 1,99 €, carte premium 1,99 €, fichiers prêts à imprimer 2,99 €.
- **Paiement** : pas encore de paiement en ligne. Un achat reste « en attente » ; dans l'admin, **Achats** → cocher → « Marquer payé ».
  `MIEL_DEMO_PAYMENTS=1` dans `.env` active les achats tout de suite (démonstration ; activé par défaut si `DEBUG=1`).
- Les événements créés avant la v1.13.0 passent en offre **Bêta** : tout reste ouvert, sans limite.

## Miel Pro et Miel Academy

- **Miel Pro** (`/app/pro/`) : Pro 5 et Pro 12, au mois ou à l'année (2 mois offerts). 19 € / 39 € par mois pour les partenaires
  certifiés, 39 € / 69 € sinon. Le quota compte les événements **actifs en même temps** (un événement passé depuis plus d'un jour libère sa place).
  Les nouveaux événements d'un pro passent sur son compte (offre `pro`) tant qu'il reste de la place ; « Rattacher à Pro » pour un événement existant.
  Logo et nom sur les pages invités ; lien **accès client** (`/client/<jeton>/`) en lecture seule, sans compte.
  Compte arrêté ou expiré : ses événements Pro passent en lecture seule (rien n'est supprimé).
- **Miel Academy** (`/academie/`) : vendue à part, 79 €, ou 39 € jusqu'au 25 mars 2027 inclus. 6 modules (contenu dans
  `events/academy_content.py` : ajouter les liens des vidéos dans le champ `video`), quiz réussi à 80 %, certificat PDF
  « Partenaire Miel certifié » valable 2 ans, vérifiable sur `/certificat/<numéro>/`. Certification de l'outil, pas un diplôme officiel.
- **Paiement** : comme les offres, pas encore de paiement en ligne. Dans l'admin : **Comptes Pro** → « Activer / prolonger »,
  **Inscriptions Academy** → « Marquer payé ». Suivi : **Progression Academy**, **Certificats**.

## Tâches de fond (planificateur intégré)

Les tâches de fond de Miel sont déclarées dans `events/scheduler.py` :

| Tâche | Fréquence |
|---|---|
| ⏰ Alerter : rappels, budget, réponses | toutes les 15 minutes |
| ✨ Moments forts : photos manquantes | toutes les 5 minutes |
| 🗑 Corbeille, comptes non activés, vieilles notifications | chaque jour à 03:10 |
| 🤖 IA : propositions de réponses | chaque jour à 04:20 |
| 📲 Telegram : liaisons (seulement sans webhook) | toutes les minutes |

APScheduler et Celery beat ont besoin de threads, que PythonAnywhere désactive dans les sites web. Le planificateur
de Miel n'en a pas besoin :

- **Par défaut**, les visites du site déclenchent les tâches dues, juste après l'envoi de la page (le visiteur n'attend pas),
  au plus une vérification par minute. Une tâche n'est jamais lancée deux fois en même temps (réservation dans la base).
- **Hébergement avec processus permanent** (PythonAnywhere payant : *Always-on task*) : `python manage.py run_scheduler`,
  et `SCHEDULER_ON_REQUEST=0` dans le `.env`.
- **À la main** : `python manage.py run_tasks` (toutes), `--alerter`, `--moments`, ou `--due` (seulement celles qui sont dues).

Admin → **Tâches planifiées** : dernier passage, résultat, prochain passage, activer/désactiver, « ▶ Lancer maintenant ».

## Notifications de l'organisateur

Chaque alerte arrive à l'organisateur par **e-mail**, dans **Miel** (cloche 🔔 dans l'en-tête, bulle au-dessus de l'assistant)
et sur **Telegram** s'il l'a relié (🔔 → « Relier mon Telegram » : le bot reçoit `/start`, le lien ne sert qu'une fois ;
`/stop` dans Telegram pour arrêter). Les délégués reçoivent toujours les leurs par e-mail, WhatsApp ou Telegram.

## Configuration de Miel (admin)

Tokens, clés et réglages d'e-mail se règlent dans l'admin → **⚙️ Configuration de Miel** (superutilisateur).
Un champ vide garde la valeur du `.env`. Les secrets sont chiffrés avec `CONFIG_KEY` :

```
python manage.py config_key --write   # une seule fois, puis Reload
```

Garde une copie de cette clé : sans elle, il faudrait ressaisir les secrets de la page.

## Assistant IA (Claude)

1. Crée une clé API sur la Console Claude (platform.claude.com) et colle-la dans l'admin → ⚙️ Configuration → Assistant IA.
2. Coche « Assistant IA activé », puis « Tester l'IA ».
3. Les questions de l'aide passent d'abord par l'IA (limite par utilisateur et par jour), sinon par les mots-clés.
4. Chaque jour (`run_tasks`) ou à la demande (`python manage.py ai_suggest`, ou l'action « 🤖 Demander une proposition »
   dans Questions sans réponse), l'IA prépare des propositions : admin → 💡 Propositions de l'IA → « ✅ Publier ».

Le compte gratuit PythonAnywhere ne peut pas joindre l'API : il faut un compte payant (ou un autre hébergement).

## Avant la production (obligatoire)

- [ ] **Token Telegram** : changer celui de @MielProdBOT (affiché pendant les tests) → @BotFather, `/revoke`, nouveau token dans `TELEGRAM_BOT_TOKEN`.
- [ ] **`.env`** : `DEBUG=False`, `SECRET_KEY` longue et unique, `ALLOWED_HOSTS` et `CSRF_TRUSTED_ORIGINS` avec le vrai domaine.
- [ ] **E-mails** : vrai envoi configuré (compte Gmail dédié + mot de passe d'application) et testé : inscription, mot de passe oublié, Alerter.
- [ ] **Clé `CONFIG_KEY`** (page Configuration) : copie dans un gestionnaire de mots de passe.
- [ ] **Admin** : mot de passe fort et unique pour le superutilisateur.
- [ ] **Sauvegardes** : copie régulière de `db.sqlite3` et du dossier `media/` (pas de sauvegarde automatique en gratuit).
- [ ] **Conditions d'utilisation** à jour avec les services tiers utilisés (IA, GIPHY, e-mails).
- [ ] **Traductions** relues par des personnes qui parlent chaque langue.
- [ ] **Hébergement** : compte payant si Telegram, l'IA ou plus d'espace disque sont nécessaires.
- [ ] **PythonAnywhere gratuit** : prolonger le site chaque mois (onglet Web → « Run until 1 month from today »).

## Versions

Le numéro est dans `VERSION`, le détail dans `CHANGELOG.md`, et chaque version est gardée dans une branche `version/vX.Y.Z`.
Il s'affiche en haut de l'admin.

- Voir les versions : `git fetch && git branch -r | grep version/`
- Revenir à une version sur le serveur : `git fetch && git checkout version/v1.0.0`, puis `python manage.py collectstatic --noinput` et **Reload**
- Revenir à la dernière : `git checkout main && git pull`

## Organisation du code

| Dossier / fichier | Rôle |
|---|---|
| `events/models.py` | Événement, lieux, histoire, catégories, invités, vœux, moments, Alerter, rôles, tables, cadeaux |
| `events/services/seating.py` | Algorithme de répartition des tables (testé) |
| `events/services/alerter.py` | Rappels, budget, paliers d'invités, contrôle des photos |
| `events/services/pdf.py` | Carte d'invitation et plan de table en PDF (polices DejaVu : accents et lingala) |
| `events/views_api.py` | API JSON : `/api/e/…` pour l'organisateur, `/api/p/…` pour les invités |
| `events/consumers.py` | WebSocket d'un événement (moments, vœux, réactions, arrivées) |
| `static/miel/js/` | Assistant, panneau, plan de table, outils communs (temps réel, moments) |
| `templates/events/` | Pages organisateur et invités, 2 sites, 3 cartes |
| `events/i18n_catalog.py` | Traductions de l'interface invités |

## Traductions

L'interface invités est traduite avec l'i18n de Django : Google Translate n'est plus utilisé.
- Les textes sources sont en français, dans les templates (`{% translate "…" %}`).
- Les traductions sont dans `events/i18n_catalog.py`. `python manage.py build_translations` génère les fichiers `.po` et `.mo`, sans avoir besoin de l'outil gettext.
- **Interface de l'organisateur** (panneau, assistant, Miel Pro, Academy…) : catalogue `events/ui_catalog.py` (anglais, italien, lingala) et `events/ui_lang/` (chinois, swahili, japonais), puis `python manage.py build_ui_i18n`. Dans le navigateur, `MielUI.missing` liste les textes encore sans traduction.
- **Contenu de Miel Academy** : `events/academy_lang/<langue>.py`, même ordre que `events/academy_content.py` (les réponses du quiz doivent rester dans le même ordre).
- **Lingala** : seuls les textes déjà présents dans les anciens modèles sont traduits. `python manage.py build_translations --missing` liste ce qui manque à compléter. Tout texte non traduit s'affiche en français.

## Reste à faire

- **Paiement et abonnements** : prochaine étape.
- **WhatsApp Business API** : le code est prêt (`events/services/notify.py`). Il faut un compte Meta validé, puis remplir `WHATSAPP_TOKEN` et `WHATSAPP_PHONE_ID`.
- **Éditeur photo avancé du mur** (filtres, stickers, recadrage) et **galerie photos du site** de l'ancienne version : à reprendre.

## Photos du mur vers Telegram (liaison par jeton)
1. Crée le bot avec @BotFather, puis mets dans les variables d'environnement `TELEGRAM_BOT_TOKEN`, `TELEGRAM_BOT_USERNAME` (sans @) et `TELEGRAM_WEBHOOK_SECRET` (au moins 16 caractères).
2. Dans @BotFather : `/setprivacy` → **Disable**, pour que le bot lise le jeton collé dans un groupe. (Le bouton « Ajouter Miel à un groupe » marche même sans cela.)
3. Une fois le site en ligne : `python manage.py telegram_setup --url https://ton-domaine` (webhook). En local, sans adresse publique : `python manage.py telegram_setup --poll`.
4. L'organisateur relie ses groupes ou canaux à l'étape « Photos sur Telegram » de l'assistant ; chaque photo du mur part vers tous les groupes reliés.

## Aide de l'assistant
- Les réponses de départ (`events/help_kb.py`) sont chargées au premier `migrate`. `python manage.py load_help --update` met à jour les réponses de Miel sans toucher à celles créées dans l'admin.
- Admin → « aide : questions sans réponse » : les questions que l'assistant n'a pas comprises, classées par nombre de demandes, avec un bouton « Créer la réponse ». La nouvelle réponse sert tout de suite.
- Admin → « aide : réponses » : modifier un texte (par exemple les prix), ajouter des mots-clés, voir les 👍 / 👎.
