"""Miel Academy : contenu des 6 modules (texte, vidéo, exercice, quiz).

Chaque module : une vidéo courte (lien YouTube à ajouter quand elle est tournée : champ "video"),
un texte, un exercice pratique dans Miel et un quiz de 5 questions (réussi à 80 % : 4 bonnes réponses sur 5).
Les questions portent sur l'outil Miel : c'est une certification de l'outil, pas un diplôme officiel.

Pour modifier une question : garder 3 choix, "ok" = numéro de la bonne réponse (0, 1 ou 2).
"""

PASS_SCORE = 80

MODULES = [
    {
        "key": "decouvrir",
        "title": "Découvrir Miel et son assistant",
        "minutes": 15,
        "video": "",
        "text": [
            "Miel est un site interactif qui guide l'organisateur à chaque étape de son événement : mariage, anniversaire, baptême, dîner ou événement d'entreprise.",
            "Tout commence par « ✨ Nouvel événement ». L'assistant pose ensuite les questions une par une : type, nom, date, lieux, langues, services. Le bouton Pause garde la place exacte, le bouton Menu permet de revenir à n'importe quelle partie.",
            "Les services se choisissent par événement : carte d'invitation et RSVP, liste de cadeaux, plan de table, Alerter, mur des vœux, moments forts et site du mariage. On peut en ajouter ou en retirer à tout moment.",
            "Le panneau de contrôle rassemble tout : réponses, personnes confirmées, arrivées le jour J, budget, liens à partager. Pour un pro, c'est l'écran à montrer au client pendant les rendez-vous.",
        ],
        "exercise": "Crée un événement de test (par exemple « Mariage démo »), avance avec l'assistant jusqu'aux services, mets en pause, puis reprends depuis le menu.",
        "quiz": [
            {"q": "Comment l'assistant guide-t-il la création d'un événement ?", "a": ["Avec un long formulaire unique", "Avec des questions une par une, qu'on peut mettre en pause", "Il faut tout remplir depuis l'admin"], "ok": 1},
            {"q": "Que fait le bouton Pause de l'assistant ?", "a": ["Il supprime les réponses", "Il garde la place exacte pour reprendre plus tard", "Il envoie l'invitation"], "ok": 1},
            {"q": "Les services d'un événement…", "a": ["se choisissent une fois pour toutes", "se choisissent par événement et se modifient à tout moment", "sont les mêmes pour tous les événements"], "ok": 1},
            {"q": "Où voir d'un coup d'œil réponses, budget et arrivées ?", "a": ["Dans le panneau de contrôle", "Dans les e-mails seulement", "Sur l'écran géant"], "ok": 0},
            {"q": "Miel sert à organiser…", "a": ["uniquement des mariages", "mariages, anniversaires, baptêmes, dîners et événements d'entreprise", "uniquement des événements d'entreprise"], "ok": 1},
        ],
    },
    {
        "key": "invitations",
        "title": "Invitations, RSVP et accessibilité",
        "minutes": 20,
        "video": "",
        "text": [
            "La carte d'invitation existe en plusieurs modèles (Botanique, Moderne, Rose romantique, Minimaliste scandinave, Luxe doré). La photo se recadre avec un point de cadrage et un zoom, pour un rendu net sur téléphone comme en PDF.",
            "Chaque invité reçoit un lien. Il répond (RSVP) dans sa langue : Miel propose sept langues, dont le lingala, le swahili, le chinois et le japonais. Ses accompagnants et ses enfants sont comptés à part.",
            "L'organisateur choisit quels besoins demander : audition (et langue des signes), mobilité, vue, alimentation, autre. Ces informations servent ensuite au plan de table et au jour J.",
            "Conseil pro : vérifiez avec le client la langue principale de chaque famille avant l'envoi, et testez le lien vous-même sur un téléphone.",
        ],
        "exercise": "Dans ton événement démo, choisis un modèle de carte, recadre la photo, ajoute une deuxième langue, puis réponds toi-même au RSVP depuis un téléphone.",
        "quiz": [
            {"q": "Combien de langues Miel propose-t-il aux invités ?", "a": ["2", "7", "12"], "ok": 1},
            {"q": "Qui choisit les besoins d'accessibilité demandés au RSVP ?", "a": ["L'organisateur", "Chaque invité au hasard", "Personne, ils sont toujours tous demandés"], "ok": 0},
            {"q": "À quoi servent les besoins indiqués par les invités ?", "a": ["À rien, ils sont seulement stockés", "Au plan de table et à l'organisation du jour J", "À calculer le prix"], "ok": 1},
            {"q": "Comment adapter la photo de la carte ?", "a": ["Avec un point de cadrage et un zoom", "Il faut la retoucher ailleurs", "On ne peut pas"], "ok": 0},
            {"q": "Avant d'envoyer les invitations d'un client, un pro doit…", "a": ["envoyer sans tester", "tester le lien sur un téléphone et vérifier les langues", "imprimer toutes les cartes"], "ok": 1},
        ],
    },
    {
        "key": "tables",
        "title": "Invités et plan de table",
        "minutes": 20,
        "video": "",
        "text": [
            "Les catégories (famille, amis, collègues…) aident à regrouper les invités. Les tables d'honneur se gèrent à part.",
            "Le placement automatique propose un plan en tenant compte des catégories, des langues de conversation, des enfants (avec les parents en dessous d'un âge choisi, ou à la table des enfants) et des besoins (mobilité près de l'entrée, audition près de la scène).",
            "On peut ensuite déplacer chaque personne à la main. Le plan s'exporte en PDF A4 ou en grande affiche SVG pour l'imprimeur.",
            "Conseil pro : faites valider le plan par le client deux semaines avant, puis figez-le ; les dernières réponses se placent à la main.",
        ],
        "exercise": "Ajoute trois catégories et une dizaine d'invités de test, lance le placement automatique, puis déplace deux personnes à la main.",
        "quiz": [
            {"q": "Le placement automatique tient compte…", "a": ["seulement de l'ordre d'arrivée des réponses", "des catégories, des langues, des enfants et des besoins", "du prénom des invités"], "ok": 1},
            {"q": "Après le placement automatique, peut-on déplacer une personne ?", "a": ["Oui, à la main", "Non, il faut tout recommencer", "Seulement depuis l'admin"], "ok": 0},
            {"q": "Où placer en priorité un invité à mobilité réduite ?", "a": ["Au fond de la salle", "Près de l'entrée et des passages", "Peu importe"], "ok": 1},
            {"q": "Quels formats d'impression du plan existent ?", "a": ["PDF A4 et grande affiche SVG", "Seulement une capture d'écran", "Word"], "ok": 0},
            {"q": "Quand faire valider le plan par le client ?", "a": ["Le jour même", "Environ deux semaines avant, puis le figer", "Jamais"], "ok": 1},
        ],
    },
    {
        "key": "alerter",
        "title": "Alerter : tâches, rappels, budget et délégués",
        "minutes": 20,
        "video": "",
        "text": [
            "Alerter est la liste des choses à faire. Chaque tâche a une date et une heure modifiables ; tant qu'on ne la change pas, Miel la recalcule automatiquement à partir de la date de l'événement (« ↺ revenir à l'automatique »).",
            "Pour chaque tâche, on choisit les moments des rappels : 1 semaine, 3 jours, 1 jour, 3 h, 1 h avant, ou à l'heure. Les rappels arrivent par e-mail, dans Miel (cloche et assistant) et sur Telegram si le compte est relié.",
            "Les rôles permettent de déléguer : témoin, traiteur, DJ… Chaque délégué reçoit ses propres rappels.",
            "Le budget suit les dépenses par poste ; Miel prévient à 80 % et au-delà de 100 %.",
        ],
        "exercise": "Crée une tâche « Confirmer le traiteur », change sa date, choisis deux moments de rappel, puis délègue-la à un rôle « Traiteur ».",
        "quiz": [
            {"q": "Que se passe-t-il pour une tâche dont on n'a pas changé la date ?", "a": ["Elle reste figée", "Miel la recalcule à partir de la date de l'événement", "Elle est supprimée"], "ok": 1},
            {"q": "Par où arrivent les rappels ?", "a": ["E-mail, Miel (cloche et assistant) et Telegram si relié", "Seulement par courrier", "Seulement par SMS"], "ok": 0},
            {"q": "Que permet le bouton « ↺ revenir à l'automatique » ?", "a": ["Supprimer la tâche", "Laisser à nouveau Miel calculer la date", "Changer de langue"], "ok": 1},
            {"q": "À quoi servent les rôles ?", "a": ["À déléguer des tâches avec leurs propres rappels", "À changer les couleurs", "À bloquer les invités"], "ok": 0},
            {"q": "Quand Miel prévient-il pour le budget ?", "a": ["Jamais", "À 80 % et au-delà de 100 %", "Seulement à 10 %"], "ok": 1},
        ],
    },
    {
        "key": "jour-j",
        "title": "Le jour J : mur, moments forts, écran géant, direct",
        "minutes": 20,
        "video": "",
        "text": [
            "Le mur des vœux reçoit les messages des invités ; les photos et vidéos partent directement vers le groupe Telegram de l'événement.",
            "Les moments forts (révélation avec compte à rebours et photo, message surprise, compte à rebours vers une heure) s'affichent en même temps sur les téléphones et sur l'écran géant.",
            "L'écran géant montre les vœux en direct, avec sous-titres, musique en visuel et le bouton « 🎶 Lancer la musique » pour jouer la chanson choisie.",
            "Le direct vidéo (YouTube, Vimeo ou Facebook) permet aux invités absents de suivre la cérémonie depuis le site et le mur ; l'écran géant peut l'afficher aussi.",
            "Conseil pro : testez l'écran géant et le son dans la salle la veille, avec le vrai câble et la vraie connexion.",
        ],
        "exercise": "Ouvre l'écran géant de ton événement démo, publie un vœu depuis ton téléphone, prépare un moment « message surprise » et lance-le.",
        "quiz": [
            {"q": "Où partent les photos et vidéos envoyées par les invités ?", "a": ["Sur le groupe Telegram de l'événement", "Elles sont perdues", "Dans un e-mail à chaque invité"], "ok": 0},
            {"q": "Où s'affichent les moments forts ?", "a": ["Seulement dans l'admin", "En même temps sur les téléphones et l'écran géant", "Seulement sur papier"], "ok": 1},
            {"q": "Pourquoi faut-il appuyer sur « 🎶 Lancer la musique » ?", "a": ["Les navigateurs demandent un geste avant de jouer du son", "Pour payer la musique", "Pour l'enregistrer"], "ok": 0},
            {"q": "Quels liens de direct vidéo Miel accepte-t-il ?", "a": ["N'importe quel site", "YouTube, Vimeo ou Facebook", "Seulement des fichiers MP4"], "ok": 1},
            {"q": "Quand tester l'écran géant ?", "a": ["Jamais, il marche toujours", "La veille, dans la salle, avec le vrai matériel", "Après l'événement"], "ok": 1},
        ],
    },
    {
        "key": "pro",
        "title": "Travailler en pro avec Miel",
        "minutes": 15,
        "video": "",
        "text": [
            "Miel Pro réunit tous vos événements dans un tableau de bord. Le quota compte les événements actifs en même temps (Pro 5 ou Pro 12) : un événement passé libère sa place.",
            "Votre logo apparaît sur les invitations et le site de vos clients. Le lien « accès client » permet au client de suivre son événement (réponses, personnes confirmées, tâches) sans compte et sans rien pouvoir casser.",
            "Pour les particuliers, Miel commence par un essai gratuit de 5 jours pour 5 personnes ; les forfaits se paient une seule fois par événement, sans abonnement. Les invités ne paient jamais.",
            "Le certificat « Partenaire Miel certifié » est valable 2 ans. C'est une certification de l'outil Miel, pas un diplôme officiel : présentez-le ainsi à vos clients.",
        ],
        "exercise": "Ouvre ton espace Pro, ajoute ton logo, rattache ton événement démo et crée son lien d'accès client ; ouvre ce lien dans une fenêtre privée.",
        "quiz": [
            {"q": "Que compte le quota Miel Pro ?", "a": ["Le nombre total d'événements depuis toujours", "Les événements actifs en même temps", "Le nombre d'invités"], "ok": 1},
            {"q": "Que permet le lien d'accès client ?", "a": ["Suivre l'événement sans compte, en lecture seule", "Supprimer l'événement", "Changer le forfait"], "ok": 0},
            {"q": "Les invités paient-ils quelque chose ?", "a": ["Oui, 1 € chacun", "Jamais", "Seulement pour le RSVP"], "ok": 1},
            {"q": "Comment présenter le certificat Miel à un client ?", "a": ["Comme un diplôme d'État", "Comme une certification de l'outil Miel, valable 2 ans", "Comme une licence d'agence de voyage"], "ok": 1},
            {"q": "Combien dure l'essai gratuit pour un particulier ?", "a": ["5 jours, pour 5 personnes", "1 an", "Il n'y a pas d'essai"], "ok": 0},
        ],
    },
]

BY_KEY = {m["key"]: m for m in MODULES}


# ------------------------------------------------------------------ langues
_CACHE = {}


def _translations(lang):
    if lang in _CACHE:
        return _CACHE[lang]
    tr = {}
    if lang and lang != "fr":
        import importlib
        try:
            tr = importlib.import_module(f"events.academy_lang.{lang}").M
        except ImportError:
            tr = {}
    _CACHE[lang] = tr
    return tr


def modules_for(lang):
    """Les modules dans la langue de l'interface. Ce qui manque reste en français.
    Les bonnes réponses ("ok") et les clés ne changent pas : le quiz se corrige pareil dans toutes les langues."""
    tr = _translations(lang)
    if not tr:
        return MODULES
    out = []
    for m in MODULES:
        t = tr.get(m["key"]) or {}
        mm = dict(m)
        mm["title"] = t.get("title") or m["title"]
        if len(t.get("text") or []) == len(m["text"]):
            mm["text"] = t["text"]
        mm["exercise"] = t.get("exercise") or m["exercise"]
        tq = t.get("quiz") or []
        mm["quiz"] = [{**q, "q": tq[i]["q"], "a": tq[i]["a"]} if i < len(tq) and len(tq[i].get("a") or []) == len(q["a"]) else q
                      for i, q in enumerate(m["quiz"])]
        out.append(mm)
    return out


def by_key_for(lang):
    return {m["key"]: m for m in modules_for(lang)}
