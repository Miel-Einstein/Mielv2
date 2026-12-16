# Journal des versions de Miel

Chaque version est gardée dans GitHub dans sa propre branche (`version/v1.0.0`, `version/v1.1.0`…), qui ne bouge plus jamais.

- **Majeur** (2.0.0) : gros changement qui demande une action particulière.
- **Mineur** (1.1.0) : nouvelle fonctionnalité.
- **Correctif** (1.0.1) : correction de bug.

Revenir à une version sur le serveur : `git fetch` puis `git checkout version/v1.0.0`, puis `collectstatic` et **Reload**.
Revenir à la dernière version : `git checkout main && git pull`.

## v1.21.2 — 2026-12-17
- Pages de connexion, d'inscription et de mot de passe oublié : 4 langues en boutons (FR, EN, IT, LN) et les autres (中文, Kiswahili, 日本語, Español, Português) dans un menu 🌐 ▾, comme sur miel.events. Si une de ces langues est choisie, le bouton du menu l'affiche. Sur mobile, les boutons sont centrés et ne débordent plus.

## v1.21.1 — 2026-12-17
- Site public : la palette des couleurs s'ouvre centrée sous son bouton (elle partait vers la gauche). Sur mobile, elle sortait de l'écran par la gauche et restait invisible : les menus Couleurs et Langue s'ouvrent maintenant centrés sur l'écran, juste sous leur bouton. Ouvrir un menu ferme l'autre.

## v1.21.0 — 2026-12-17
- En-tête : on revient au mot « Miel » seul (site public et espace organisateur). Le logo M doré reste l'icône de l'onglet et celui déclaré à Google.
- Espagnol 🇪🇸 et portugais du Brésil 🇧🇷 partout, plus seulement pour les invités : interface organisateur (environ 1 270 textes, choix dans 🎨 → « Langue de Miel »), Miel Academy (6 modules et quiz), réponses de l'aide de l'assistant, e-mails d'activation et de mot de passe oublié, notifications (Alerter, forfaits, Miel Pro, certificat PDF, Telegram) et message de partage de l'invitation.
- Messages d'erreur côté invités (RSVP, mur des vœux, photos, cadeaux) traduits dans la langue de la page invité, dans les 9 langues. Ils étaient toujours en français.
- Réponses de l'aide « langue de Miel » et « langues des invités » : les 9 langues sont listées. Après le déploiement, la commande `load_help --update` (déjà dans le pre-deploy Railway) met l'aide à jour.

## v1.20.0 — 2026-12-16
- Logo Miel (M doré) : vraies icônes du site (favicon.ico, 48/96/192 px, icône iPhone, manifeste), logo dans l'en-tête du site public et de l'espace organisateur, logo déclaré à Google (données structurées « Organization »). L'ancien 🍯 en code n'était pas lisible par Google.
- Données pour Google : prix maximum corrigé (119 € au lieu de 219 €), balise og:locale corrigée (fr_FR…).
- Bouton ✕ en haut de toutes les fenêtres (Préférences : langue et couleur de fond, et les autres), comme celui de l'assistant.
- Deux nouvelles langues pour les invités et le site public : espagnol 🇪🇸 et portugais du Brésil 🇧🇷 (pages invités, carte, RSVP, mur, Y aller, écran géant, plan de table et cartes imprimés, message Telegram, pages publiques /es/ et /pt/). Miel compte maintenant 9 langues. L'interface organisateur et l'Academy restent pour l'instant dans les 7 langues d'avant.

## v1.19.0 — 2026-12-13
- Forfaits selon le type d'événement : un mariage ne voit et ne peut acheter que Mariage Essentiel ou Complet (plus de Grande fête à 14,90 € pour un mariage), une entreprise le forfait Entreprise, les autres fêtes Fête ou Grande fête. Le type d'événement ne peut plus changer après l'achat d'un forfait.
- Mariage Complet mieux différencié : le placement automatique des tables et les délégués de l'Alerter deviennent des fonctions premium, incluses dans Complet, Grande fête, Entreprise, Pro et Bêta. L'Essentiel garde le plan de table à la main et l'Alerter pour soi.
- Page Tarifs (7 langues) mise à jour avec ce partage.
- « Prix solidaires en Afrique » retiré du site en attendant le paiement mobile money (Paystack).

## v1.18.0 — 2026-12-13
- Mariage Prestige retiré de la vente : le domaine personnalisé, les cérémonies liées et l'aide prioritaire n'existent pas encore. Il reste défini pour les événements qui l'auraient déjà.
- Page Tarifs (7 langues) alignée sur ce que fait vraiment Miel : l'essai n'inclut pas les fonctions premium ; Fête = direct vidéo et fichiers à imprimer, sans écran géant ni carte premium ; Mariage Essentiel = tous les services du mariage sauf l'écran géant ; Mariage Complet = Essentiel + écran géant et invités illimités ; Entreprise sans facture TVA ni logo (pas encore disponibles).
- Page Pro : « Modèles réutilisables » retiré (pas encore disponible). Accueil : les sous-titres en direct passent par l'écran géant, ce n'est plus annoncé « dans toutes les offres ».
- Assistant : réponses « Combien coûte Miel ? » et « Comment payer ? » à jour (anciens prix 10 € / 25 € et « bêta gratuite » retirés). Elles se mettent à jour avec `load_help --update`.

## v1.17.0 — 2026-12-13
- E-mails par l'API de Brevo quand `BREVO_API_KEY` est réglée (le SMTP est bloqué sur Railway Hobby). Inscription, mot de passe oublié, Alerter et avertissements passent par Brevo ; le bouton « M'envoyer un e-mail de test » de la page Configuration aussi.
- Fichiers envoyés (photos du mur, logos Pro, photos des cartes, MP3) dans un bucket S3 (Railway Bucket, ou tout stockage compatible) dès que `BUCKET` est réglée. Bucket privé : liens signés valables 24 h. Sans bucket, rien ne change (disque local).
- README : déploiement Railway mis à jour (Postgres, Bucket, Brevo, pre-deploy).

## v1.16.0 — 2026-12-13
- Traductions : Miel Pro et Miel Academy suivent enfin la langue de l'interface (anglais, italien, lingala, chinois, swahili, japonais). Pages Pro, accès client, vérification du certificat, Academy et pages des modules.
- Contenu des 6 modules de l'Academy (leçons, exercices, quiz) traduit dans les 6 langues (`events/academy_lang/`). Le quiz se corrige pareil dans toutes les langues (mêmes bonnes réponses).
- Certificat PDF dans la langue de l'utilisateur, avec la police chinoise/japonaise si besoin.
- Avertissements d'offre (complet, fin d'essai, achat confirmé) et notifications Pro/Academy envoyés dans la langue du compte de l'organisateur (e-mail, Telegram, cloche).
- Textes oubliés traduits : menu (Site, RSVP, Miel Pro, Academy), activation du compte, « Vérifie ta boîte mail », gestion des cadeaux, plan de table, assistant (besoins d'accessibilité, rôles, fond), Alerter, messages d'erreur.
- Lingala, swahili, chinois et japonais : première version, à faire relire par des personnes qui parlent chaque langue.

## v1.15.0 — 2026-12-09
- Écran géant : bouton « ⛶ Vidéo en plein écran » sur le direct. Les vœux flottants restent visibles par-dessus la vidéo, et un bouton « ▦ QR code » en bas à gauche affiche ou cache le QR du mur. ✕ ou Échap pour quitter.
- Le lecteur vidéo n'a plus son propre plein écran sur l'écran géant (il cachait les vœux) : on utilise celui de Miel.
- QR codes à imprimer (panneau → Liens à partager) : image PNG du QR du mur ou de l'invitation, et PDF avec une affiche A4 + 4 cartes de table à découper. Le PDF fait partie des « fichiers prêts à imprimer » (forfait ou petit plus) ; le PNG est toujours libre.
- Alerter plus clair : la case s'appelle « Fait » (les rappels s'arrêtent), et un bouton « 🚫 Je n'en veux pas » retire une tâche ; les tâches retirées se remettent en bas de la liste (« ↺ Remettre »). Dates, heures et rappels inchangés.

## v1.14.0 — 2026-12-09
- Miel Pro : espace `/app/pro/` avec formules Pro 5 et Pro 12 (19 € / 39 € par mois pour les partenaires certifiés, 39 € / 69 € sinon, annuel = 2 mois offerts), quota d'événements actifs en même temps, tableau de tous les événements, « Rattacher à Pro ».
- Marque du pro (nom et logo) en bas des invitations, du site et du mur de ses événements Pro.
- Accès client : lien privé en lecture seule (réponses, personnes confirmées, préparatifs, liens), sans compte.
- Miel Academy : 6 modules (vidéo à venir, texte, exercice, quiz de 5 questions réussi à 80 %), progression, certificat PDF « Partenaire Miel certifié » valable 2 ans avec QR code et page de vérification publique. Prix : 79 €, ou 39 € jusqu'au 25 mars 2027.
- Le certificat est présenté clairement comme une certification de l'outil Miel, pas un diplôme officiel.
- Admin : Comptes Pro (activer / prolonger), Inscriptions Academy (marquer payé), Progression, Certificats. Pas encore de paiement en ligne.
- Menu : « Mes événements », « Miel Pro », « Academy ». Migration 0022.

## v1.13.0 — 2026-12-09
- Offres : chaque nouvel événement commence par un essai gratuit de 5 jours pour 5 personnes, sans carte bancaire.
- Barre d'essai dans le panneau : temps restant, places utilisées, bouton « 💎 Voir les offres ».
- Forfaits payés une fois (Fête, Grande fête, Mariage Essentiel / Complet / Prestige, Entreprise), -20 % pendant l'essai ; les forfaits du type d'événement sont proposés en premier.
- Petits plus : +10 invitations, prolonger l'essai de 5 jours, carte premium, fichiers prêts à imprimer. Après chaque petit plus, Miel présente les forfaits.
- Avertissements ⚠️ de l'assistant (et e-mail, Telegram) : presque complet, complet, réponse bloquée, 2 jours avant la fin, dernier jour, essai terminé. Nouvelle tâche planifiée « 💎 Offres ».
- Fin de l'essai : lecture seule, rien n'est supprimé. Les réponses RSVP au-delà de la limite sont refusées poliment.
- Fonctions premium verrouillées pendant l'essai : écran géant, direct vidéo, carte Luxe doré, plan de table PDF/SVG.
- Pas encore de paiement en ligne : les achats restent « en attente » jusqu'à « Marquer payé » dans l'admin (Achats). `MIEL_DEMO_PAYMENTS` pour la démonstration.
- Les événements existants passent en offre « Bêta » (tout ouvert). Migration 0021.

## v1.12.0 — 2026-12-09
- Écran géant : bouton « 🎶 Lancer la musique » qui joue la chanson choisie (MP3 du catalogue, ou sa vidéo YouTube en petit lecteur), en boucle.
- Direct vidéo : l'organisateur colle un lien YouTube (vidéo ou direct), Vimeo ou Facebook dans le panneau. L'écran géant l'affiche (« 📡 Direct », son coupé), et les invités à distance le suivent depuis le site, le mur et toutes les pages invités (« 📡 Suivre en direct »).
- Sécurité : seuls ces 3 services sont acceptés ; Miel fabrique lui-même l'adresse d'intégration (youtube-nocookie), dans un cadre isolé.
- Migration 0020 (`live_url`).

## v1.11.0 — 2026-12-09
- Alerter : chaque tâche, par défaut ou ajoutée, a une **date et une heure** modifiables, même si l'événement n'a pas encore de date. Une date choisie à la main ne bouge plus ; bouton « ↺ Calcul automatique » pour revenir au calcul selon la date de l'événement (9 h par défaut).
- **Moments des rappels** au choix pour chaque tâche : 1 semaine, 3 jours, 1 jour, 3 h, 1 h avant, ou à l'heure (par défaut : 1 semaine, 1 jour et à l'heure). Un rappel ne part qu'une fois, et repart si la date change.
- Le planificateur vérifie l'Alerter toutes les 15 minutes ; un rappel manqué part encore dans les 36 h.
- Migration 0019 : les dates déjà choisies à la main sont gardées et peuvent revenir au calcul automatique.

## v1.10.0 — 2026-12-09
- Vie privée : toutes les pages des invités (invitation, site, mur, écran, plan) et l'espace organisateur sont cachés à Google (`X-Robots-Tag: noindex` + balise meta).
- Vitrine publique en 7 langues : accueil et pages Mariage, Anniversaire, Baptême, Dîner, Entreprise, Tarifs et Pros, avec titres, descriptions, mots-clés dans le texte, `hreflang`, aperçu de partage, données structurées, `robots.txt` et `sitemap.xml`.
- Reprend la maquette validée : choix des couleurs de la plateforme, phrase « site interactif qui vous guide à chaque étape », continents au lieu des villes.
- « / » envoie les visiteurs vers la vitrine dans leur langue, et les organisateurs connectés vers leur espace.

## v1.9.1 — 2026-12-09
- Étape « Photos sur Telegram » de l'assistant : elle semblait bloquante, car rien ne confirmait la liaison. Nouveau bouton « 🔄 J'ai collé le jeton : vérifier » : le serveur relève tout de suite les messages du bot et affiche le groupe relié, ou explique pourquoi il n'est pas encore arrivé.
- Si le serveur ne peut pas joindre Telegram (hébergement gratuit de PythonAnywhere), l'étape le dit clairement et propose « Passer cette étape → » ; on peut la refaire plus tard depuis « ☰ Étapes ».
- Le planificateur ne tente plus la relève Telegram chaque minute quand Telegram est injoignable (vérification gardée 10 minutes).

## v1.9.0 — 2026-12-07
- Planificateur intégré à Django (`events/scheduler.py`) : l'Alerter, les moments forts, la corbeille, l'IA et la relève Telegram se lancent tout seuls. Sans thread, donc compatible PythonAnywhere gratuit : les visites du site déclenchent les tâches dues juste après l'envoi de la page. Sur un hébergement avec processus permanent : `run_scheduler`.
- Admin → « Tâches planifiées » : dernier passage, résultat, prochain passage, activer/désactiver, « ▶ Lancer maintenant ».
- Notifications dans Miel : cloche 🔔 avec compteur dans l'en-tête, bulle « 🔔 N nouvelles alertes » au-dessus de l'assistant, liste des alertes.
- Telegram pour l'organisateur : 🔔 → « Relier mon Telegram » (lien à usage unique), `/stop` pour arrêter. Les alertes y arrivent en plus de l'e-mail.
- `run_tasks` passe par le planificateur (`--due` en plus). Migration 0018.

## v1.8.0 — 2026-12-07
- Alerter : les échéances des tâches de départ ne sont plus figées (« J-365 » même si l'événement est dans 2 mois). Quand tu fixes ou changes la date de l'événement, elles s'adaptent au temps qui reste : les tâches proches gardent leur date, les plus lointaines sont resserrées dans le même ordre, et aucune ne tombe dans le passé.
- Chaque tâche affiche un compte à rebours vivant : « dans 12 jours », « Demain », « Aujourd'hui » ou « ⚠️ en retard de 3 jours ».
- La date d'une tâche se modifie d'un geste ; une date choisie à la main n'est plus jamais recalculée. Un nouveau rappel se crée avec une vraie date.
- Migration 0017 (`base_offset`) : les tâches de départ déjà créées sont reconnues et adaptées.

## v1.7.2 — 2026-12-07
- Voix de l'assistant : le français était parfois lu avec un accent anglais. Sur certains téléphones et navigateurs, la liste des voix arrive en retard ; Miel parlait alors avant de l'avoir reçue, et l'appareil prenait sa voix par défaut, souvent anglaise. Miel attend maintenant la liste, préfère une voix de la bonne région (fr-FR) et indique toujours la langue.
- Nouveau bouton 🗣 « Changer de voix » à côté de la vitesse : il passe d'une voix installée à l'autre pour la langue choisie, et le choix est mémorisé sur l'appareil.

## v1.7.1 — 2026-12-07
- Carte « Y aller » : les tuiles OpenStreetMap affichaient « Access blocked ». Le site n'envoyait pas d'en-tête Referer (politique `same-origin` de Django), exigé par OpenStreetMap. La carte envoie maintenant seulement l'adresse du site (`strict-origin-when-cross-origin`) et utilise l'adresse officielle `tile.openstreetmap.org`.

## v1.7.0 — 7 décembre 2026

Assistant IA avec Claude (API d'Anthropic), activable dans ⚙️ Configuration → Assistant IA.
- Les questions de l'aide passent d'abord par l'IA : elle comprend les formulations libres, les fautes et toutes les langues,
  répond à la première personne comme Miel, uniquement à partir des réponses de la base et du contexte (étape, type d'événement,
  nombre de réponses…), sans aucune donnée personnelle des invités. Mention « ✨ Réponse rédigée par l'IA de Miel ».
- Repli automatique sur les mots-clés si l'IA est désactivée, sans clé, en panne, ou si la limite par jour est atteinte.
- Admin → 🤖 Réponses de l'IA : chaque réponse, avec 👍/👎 des utilisateurs.
- Admin → 💡 Propositions de l'IA : brouillons de nouvelles réponses ou d'améliorations (toutes les langues), à publier en un clic.
  Créées chaque jour par `run_tasks`, à la demande par `python manage.py ai_suggest`, ou par l'action
  « 🤖 Demander une proposition à l'IA » sur les questions sans réponse et les réponses notées 👎.
- Conditions d'utilisation : un paragraphe sur l'IA s'affiche quand elle est activée.
- PythonAnywhere gratuit ne peut pas joindre l'API d'Anthropic : il faut un compte payant pour l'IA.
- Après mise à jour : `migrate`, `build_ui_i18n`, `collectstatic`.

## v1.6.0 — 7 décembre 2026

Accessibilité — tout est désactivé par défaut, l'hôte choisit.
- Assistant : nouvelle étape « Besoins des invités ». Si l'hôte répond non (par défaut), rien n'apparaît dans le RSVP.
  S'il répond oui, il choisit quoi demander : audition (et langue des signes), mobilité, vue, alimentation, autre besoin.
- RSVP : « As-tu un besoin particulier pour profiter pleinement de la fête ? (facultatif) » — sans rien promettre aux invités.
- Tableau de bord : carte « 🤝 Besoins des invités » et besoins visibles dans la liste des réponses et la copie zip.
- Écran géant : bouton « 💬 Sous-titres » (le navigateur transcrit les discours au micro ; Chrome, Edge ou Safari).
  Si l'organisateur est connecté sur cet ordinateur, les sous-titres arrivent aussi sur le téléphone des invités (mur des vœux).
- Écran géant : bouton « 🎵 Musique en visuel » (barres qui suivent la musique captée au micro, titre qui pulse sur les basses).
- Mur des vœux, si l'hôte demande l'audition : bouton « 📳 Sentir la musique » (le téléphone vibre sur les basses ; Android).
- Après mise à jour : `migrate`, `build_translations`, `build_ui_i18n`, `collectstatic`.

## v1.5.0 — 7 décembre 2026

- Mur des vœux : barre d'écriture façon chat (texte, émojis rapides ❤️🥂🎉, bouton GIF, envoi ➤), collée en bas de l'écran sur téléphone, vœux en bulles.
- GIF avec GIPHY : panneau qui monte du bas, tendances, recherche et suggestions (amour, mariage, félicitations…), dans la langue de l'invité.
  Seuls les GIF tout public (« G ») sont proposés, et le serveur n'accepte que des liens GIPHY. Mention « Powered by GIPHY ».
- Un vœu peut être un GIF seul, un texte seul, ou les deux.
- GIF affichés aussi sur l'écran géant, dans les vœux flottants et dans les vœux récents du tableau de bord.
- Activation : créer une clé gratuite sur developers.giphy.com, la coller dans ⚙️ Configuration → GIF. Sans clé, le bouton GIF n'apparaît pas.
- Après mise à jour : `migrate`, `build_translations`, `collectstatic`.

## v1.4.0 — 7 décembre 2026

- Trois nouvelles langues : **chinois simplifié** 🇨🇳, **swahili** 🇹🇿 et **japonais** 🇯🇵.
  - Interface de l'organisateur (897 textes), pages des invités (carte, RSVP, mur, site, cadeaux, itinéraire).
  - Aide de Miel (73 réponses) et recherche adaptée au chinois et au japonais (sans espaces entre les mots).
  - E-mails (activation, mot de passe oublié), rappels de l'Alerter, message Telegram, message d'invitation à partager.
  - Dates au bon format (« 2027年1月19日 火曜日 », « Jumanne 19 Januari 2027 »).
  - PDF (plan de table, carte) : police Noto Sans SC pour les caractères chinois et japonais.
  - Voix du bot en chinois, japonais et swahili si l'appareil en a une.
- Liste des langues centralisée dans `events/languages.py` (drapeaux, noms, formats).
- Traductions à faire relire par des personnes qui parlent chaque langue.
- Après mise à jour : `build_translations`, `build_ui_i18n`, `load_help --update`, `collectstatic`.

## v1.3.0 — 7 décembre 2026

- Inscription : le compte reste inactif jusqu'au clic sur le lien reçu par e-mail.
- E-mail d'activation aux couleurs de Miel, dans la langue choisie à l'inscription (fr, en, it, ln).
- Lien à usage unique, valable 24 h ; un nouvel e-mail annule le précédent ; renvoi limité (1/minute, 5/jour).
- Le lien ouvre une page avec un bouton « Activer mon compte » : les antivirus de messagerie qui ouvrent les liens ne l'activent pas par erreur.
- Connexion d'un compte non activé : message clair et bouton pour recevoir un nouvel e-mail.
- Comptes jamais activés supprimés après 7 jours. Les comptes existants ne sont pas concernés.
- Sans serveur d'e-mail réglé (page Configuration ou .env), l'inscription reste directe : sinon personne ne pourrait s'inscrire.
- Après mise à jour : `migrate`.

## v1.2.0 — 7 décembre 2026

- Admin : page **⚙️ Configuration de Miel** (superutilisateur seulement) : site, Telegram, e-mails, WhatsApp, assistant IA, GIF.
- Secrets chiffrés dans la base, jamais réaffichés (`••••••••ke12`) ; champ vide = on garde ; case « Effacer ».
- Un champ vide dans la page = la valeur du `.env` est utilisée (rien ne casse pendant la transition).
- Boutons : tester Telegram (et brancher le webhook), m'envoyer un e-mail de test, tester l'IA, tester GIPHY.
- Le secret du webhook Telegram est créé tout seul. Historique des changements sans les valeurs.
- Nouvelle commande `python manage.py config_key --write` : crée la clé de chiffrement `CONFIG_KEY` dans le `.env`.
- E-mails : envoyés avec les réglages de la page (console si aucun serveur n'est réglé).
- Après mise à jour : `pip install -r requirements.txt`, `migrate`, `config_key --write`, Reload.

## v1.1.0 — 7 décembre 2026

- Supprimer un événement : bouton 🗑 sur chaque carte de « Mes événements », confirmation en tapant le nom.
- Corbeille de 30 jours : restaurer, télécharger une copie, ou supprimer définitivement.
- Copie à garder (zip) : invités et vœux en CSV lisibles dans Excel, et toutes les photos.
- Suppression définitive : photos et fichiers effacés du disque (place libérée). Purge automatique après 30 jours
  (à l'ouverture de l'accueil, au plus une fois par heure, et dans `run_tasks`).
- Les liens des invités d'un événement supprimé mènent à une page « Page introuvable » aux couleurs de Miel.
- Admin : les événements de la corbeille restent visibles, avec un filtre.
- Après mise à jour : `python manage.py migrate`.

## v1.0.2 — 7 décembre 2026

- Voix : elle ne lit plus que la fenêtre du bot, et seulement quand elle est ouverte (jamais la page derrière).
- Voix : en anglais et en italien, le texte est traduit avant d'être lu (avant, elle lisait parfois le français).
- Voix : elle se tait quand on change de page ou d'onglet, et marque une pause entre les lignes.

## v1.0.1 — 7 décembre 2026

- Sécurité : le token du bot Telegram est masqué (`1234…:••••`) dans tous les messages d'erreur et les journaux.
- `telegram_setup --info` affiche le nom du bot et explique clairement quand Telegram est injoignable (compte gratuit PythonAnywhere).
- README : liste « Avant la production » des points obligatoires.

## v1.0.0 — 7 décembre 2026

Première version numérotée : tout ce qui existait avant ce jour.

- Événements avec l'assistant pas à pas (types, langues, date et lieux, photos, services).
- Cartes d'invitation (5 modèles), RSVP, QR code cliquable, téléchargement PDF et image identique à l'écran.
- Plan de table (tables spéciales, thèmes, versets), téléchargement SVG / PDF / PNG.
- Site du mariage (3 modèles, fond personnalisable), mur des vœux, écran géant avec vœux flottants, moments forts.
- Liste de cadeaux, Alerter, budget, tâches.
- Telegram : liaison par token, photos du mur envoyées en direct.
- Interface en français, anglais, italien et lingala ; palette de fond ; voix du navigateur.
- Aide de Miel : 73 réponses, questions inconnues gardées pour l'admin.
- Mot de passe oublié, conditions d'utilisation à l'inscription.
- Déploiement PythonAnywhere (`run_tasks` sans Celery).
