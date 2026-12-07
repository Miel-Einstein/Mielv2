# Journal des versions de Miel

Chaque version est gardée dans GitHub dans sa propre branche (`version/v1.0.0`, `version/v1.1.0`…), qui ne bouge plus jamais.

- **Majeur** (2.0.0) : gros changement qui demande une action particulière.
- **Mineur** (1.1.0) : nouvelle fonctionnalité.
- **Correctif** (1.0.1) : correction de bug.

Revenir à une version sur le serveur : `git fetch` puis `git checkout version/v1.0.0`, puis `collectstatic` et **Reload**.
Revenir à la dernière version : `git checkout main && git pull`.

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
