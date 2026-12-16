"""Aide de l'assistant : retrouve la meilleure réponse à une question écrite librement.

Pas d'intelligence artificielle : des mots-clés, des synonymes, une tolérance aux fautes de frappe
et le contexte (l'étape ou la page où se trouve l'utilisateur). Si rien ne correspond assez,
la question est enregistrée pour que l'équipe Miel ajoute la réponse dans l'admin.
"""
import difflib
import re
import unicodedata

STOP = set("""
le la les l un une des de du d a au aux et ou en dans sur pour par avec sans ce cet cette ces ca cela c est
je j tu te t il elle on nous vous ils elles me m mon ma mes ton ta tes son sa ses notre nos votre vos leur leurs
qui que quoi qu comment mettre mets pourquoi quand ou est-ce peux peut puis-je faire fait faut dois doit veux voudrais
y a ai as avoir etre suis es sont ne n pas plus tres bien aussi encore deja moi toi merci bonjour salut svp stp
the a an of to in on for with and or is are be can could how what why when where do does i my me you your it this that please
il lo la gli le un una di da in con per e o come cosa perche quando dove posso puoi mio mia tuo tua questo questa grazie
na ya mpo ndenge nini ezali nakoki ngai yo
kwa ni je vipi gani jinsi wapi lini nini kwenye katika au pia hii hiyo huu yangu wangu langu zangu yako wako lako
ninaweza naweza unaweza ninawezaje ninajua tafadhali asante habari
""".split())

# Chinois et japonais : pas d'espaces entre les mots → on compare des paires de caractères (bigrammes)
CJK_RE = re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uf900-\ufaff]+")
HIRAGANA_ONLY = re.compile(r"^[\u3040-\u309f]+$")
CJK_STOP = set("""如何 怎么 怎样 什么 为什么 我的 我们 你们 可以 能否 是否 一个 这个 那个 哪里 在哪 请问 吗 呢 的 了
どう どこ なぜ です ます でき ますか ください わたし 私の これ それ""".split())

SYN = {  # mot (sans accent) -> forme commune
    "foto": "photo", "photos": "photo", "image": "photo", "images": "photo", "picture": "photo", "immagine": "photo", "elili": "photo", "bilili": "photo",
    "popup": "assistant", "pop": "assistant", "bot": "assistant", "fenetre": "assistant", "assistente": "assistant", "mosungi": "assistant",
    "reouvrir": "rouvrir", "reactiver": "rouvrir", "riaprire": "rouvrir", "reopen": "rouvrir",
    "mdp": "password", "motdepasse": "password", "pass": "password",
    "tavolo": "table", "tavoli": "table", "tables": "table", "mesa": "table", "bamesa": "table",
    "regalo": "cadeau", "regali": "cadeau", "gift": "cadeau", "gifts": "cadeau", "makabo": "cadeau", "likabo": "cadeau", "cadeaux": "cadeau",
    "prezzo": "prix", "price": "prix", "tarif": "prix", "cout": "prix", "cost": "prix", "ntalo": "prix", "combien": "prix",
    "lingua": "langue", "language": "langue", "monoko": "langue", "langues": "langue",
    "invitati": "invite", "invites": "invite", "guests": "invite", "guest": "invite", "babyangami": "invite",
    "couleur": "colour", "color": "colour", "colore": "colour", "langi": "colour",
}


def norm(text):
    t = unicodedata.normalize("NFD", (text or "").lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    t = re.sub(r"[’'`]", " ", t)
    t = re.sub(r"[^a-z0-9+\u3040-\u30ff\u3400-\u9fff\uf900-\ufaff]+", " ", t)
    return " ".join(t.split())


def _cjk_bigrams(run):
    # On retire d'abord les mots vides (« 如何 », « どう »…) pour ne pas créer de paires à cheval dessus
    for w in sorted(CJK_STOP, key=len, reverse=True):
        run = run.replace(w, " ")
    parts = [p for p in run.split() if p]
    if len(parts) != 1:
        return [b for p in parts for b in _cjk_bigrams(p)]
    run = parts[0] if parts else ""
    if not run:
        return []
    if len(run) == 1:
        return [run]
    out = []
    for i in range(len(run) - 1):
        b = run[i:i + 2]
        if b in CJK_STOP or HIRAGANA_ONLY.match(b):
            continue
        out.append(b)
    return out


def tokens(text):
    out = []
    for w in norm(text).split():
        if CJK_RE.search(w):  # mot latin collé à du chinois/japonais (« Miel的语言 ») : on sépare
            for part in re.split(r"([\u3040-\u30ff\u3400-\u9fff\uf900-\ufaff]+)", w):
                if not part:
                    continue
                if CJK_RE.fullmatch(part):
                    out.extend(_cjk_bigrams(part))
                elif part not in STOP and len(part) >= 2:
                    out.append(SYN.get(part, part))
            continue
        if w in STOP or len(w) < 2:
            continue
        w = SYN.get(w, w)
        out.append(w)
    return out


def _stem(w):
    return w[:5] if len(w) > 5 else w


def _match(word, vocab):
    """Poids de la correspondance d'un mot de la question avec un ensemble de mots (exact, racine, faute de frappe)."""
    if word in vocab:
        return 1.0
    if CJK_RE.search(word):  # pas de racine ni de faute de frappe pour les bigrammes
        return 0.0
    st = _stem(word)
    if len(word) >= 4 and any(_stem(v) == st for v in vocab if len(v) >= 4):
        return 0.8
    if len(word) >= 5 and difflib.get_close_matches(word, [v for v in vocab if len(v) >= 4], n=1, cutoff=0.82):
        return 0.6
    return 0.0


def _index(entry):
    kw = set(tokens(entry.keywords))
    qs = set()
    for lang, q in (entry.question or {}).items():
        t = set(tokens(q))
        if lang in ("zh", "ja", "sw", "es", "pt"):  # ces langues n'ont pas de mots-clés : la question en tient lieu
            kw |= t
        qs |= t
    an = set()
    for a in (entry.answer or {}).values():
        an |= set(tokens(a))
    return kw, qs, an


# Questions dont les mots sont presque tous des mots vides : on les reconnaît à la phrase entière
PHRASES = [
    (re.compile(r"\b(qui (es|est|etes) (tu|vous)|tu (es|est) qui|t es qui|c est qui|qui (es|est) miel|presente(s)? toi|presentez vous|parle(s|z)? (moi|nous) de (toi|vous|miel)|dis moi qui tu es|tu t appelles?|comment tu t appelles?|ton nom|c est quoi miel|qu est ce que (c est )?miel|miel c est quoi|tu (es|est|sers|fais) (quoi|a quoi)|(a|à) quoi (tu )?sers|que fais tu|qu est ce que tu (fais|es)|tu (es|est) (un |une )?(ia|robot|humain|bot|vrai)|who are you|what is miel|what are you|tell me about (you|yourself|miel)|what do you do|are you (a )?(human|robot|bot|ai)|chi sei|cos e miel|che cos e miel|parlami di (te|miel)|cosa fai|sei (un )?(umano|robot)|nani ozali|miel ezali nini|wewe ni nani|miel ni nini|unafanya nini|wewe ni (roboti|binadamu|ai))\b"), "about"),
    (re.compile(r"(你是谁|你是什么|miel是什么|miel 是什么|介绍一下你自己|你能做什么|你是机器人|あなたは誰|あなたはだれ|miel とは|mielとは|何ができ|自己紹介)"), "about"),
    (re.compile(r"\b(comment (ca|tu|miel) (marche|fonctionne|fonctionnes)|ca marche comment|par ou (je )?commence|how (does it|do you) work|where do i start|come funziona|come funzioni|da dove comincio|inafanyaje kazi|unafanyaje kazi|nianzie wapi)\b"), "about-how"),
    (re.compile(r"(怎么用|如何使用|从哪里开始|使い方|どうやって使|どこから始め)"), "about-how"),
]

THIS_SECTION = {"section", "etape", "step", "sezione", "passo", "ici", "here", "qui", "remplir", "fill", "compilare", "cette", "this", "questa", "eteni", "bloque", "stuck", "bloccato"}


def top(question, lang="fr", context="", n=6):
    """Les n réponses de la base les plus proches (sans seuil) : le contexte donné à l'IA."""
    from events.models import HelpEntry
    entries = list(HelpEntry.objects.filter(active=True))
    words = tokens(question)
    scored = []
    for e in entries:
        kw, qs, an = _index(e)
        s = sum(max(3 * _match(w, kw), 2 * _match(w, qs), 0.5 * _match(w, an)) for w in words) / max(1.0, len(words) ** 0.5)
        if context and e.context == context:
            s += 1.0
        scored.append((s, e))
    scored.sort(key=lambda x: -x[0])
    best = [e for s, e in scored[:n] if s > 0]
    for key in ("about", "about-how", "price", "terms"):  # toujours utile pour se présenter
        hit = next((e for e in entries if e.key == key), None)
        if hit and hit not in best:
            best.append(hit)
    return best


def search(question, lang="fr", context="", entries=None):
    """Renvoie (meilleure entrée ou None, score, [autres entrées proches])."""
    from events.models import HelpEntry

    entries = list(entries if entries is not None else HelpEntry.objects.filter(active=True))
    phrase = norm(question)
    for rx, key in PHRASES:
        if rx.search(phrase):
            hit = next((e for e in entries if e.key == key), None)
            if hit:
                return hit, 5.0, []
    words = tokens(question)
    if not words:
        return None, 0.0, []
    about_here = bool(set(norm(question).split()) & THIS_SECTION)
    scored = []
    for e in entries:
        kw, qs, an = _index(e)
        s = 0.0
        hit = 0
        for w in words:
            m = max(3 * _match(w, kw), 2 * _match(w, qs), 0.5 * _match(w, an))
            if m:
                hit += 1
            s += m
        s = s / max(1.0, len(words) ** 0.5)
        if context and e.context:
            if e.context == context:
                s += 1.5 if not about_here else 4.0
            elif context.startswith("bot:") and e.context.startswith("bot:"):
                s -= 0.3
        coverage = hit / len(words)
        scored.append((s * (0.6 + 0.4 * coverage), coverage, e))
    scored.sort(key=lambda x: -x[0])
    if about_here and context:  # « comment remplir cette section ? » : l'aide de l'écran en cours passe en premier
        here = [x for x in scored if x[2].context == context]
        if here:
            scored.remove(here[0])
            scored.insert(0, (max(here[0][0], 3.0), max(here[0][1], 0.5), here[0][2]))
    best_s, best_cov, best = scored[0] if scored else (0, 0, None)
    if best is None or best_s < 2.2 or best_cov < 0.25:
        return None, best_s, [e for s, c, e in scored[:3] if s >= 1.2]
    alts = [e for s, c, e in scored[1:4] if s >= max(1.8, best_s * 0.6)]
    return best, best_s, alts


def localized(d, lang):
    d = d or {}
    return d.get(lang) or d.get("fr") or next(iter(d.values()), "")


def entry_payload(e, lang):
    return {"id": e.id, "question": localized(e.question, lang), "answer": localized(e.answer, lang),
            "actions": [{**{k: v for k, v in a.items() if k != "label"}, "label": localized(a.get("label"), lang)} for a in (e.actions or [])]}


def log_unanswered(text, lang, context, user=None, event=None):
    from events.models import UnansweredQuestion

    n = norm(text)[:500]
    if not n:
        return
    q = UnansweredQuestion.objects.filter(normalized=n, resolved__isnull=True).first()
    if q:
        q.count += 1
        q.save(update_fields=["count", "last_at"])
    else:
        UnansweredQuestion.objects.create(text=text[:500], normalized=n, lang=lang, context=context[:40],
                                          user=user if (user and user.is_authenticated) else None, event=event)


def load_builtin(update=False):
    """Charge les réponses de départ (events/help_kb.py). Avec update=True, met à jour celles de Miel sans toucher à celles de l'admin."""
    import copy

    from events.help_kb import ENTRIES
    from events.help_kb_lang import EXTRA
    from events.models import HelpEntry

    n = 0
    for d in ENTRIES:
        q, a, actions = dict(d["q"]), dict(d["a"]), copy.deepcopy(d.get("actions", []))
        x = EXTRA.get(d["key"], {})  # chinois, swahili, japonais
        q.update(x.get("q", {}))
        a.update(x.get("a", {}))
        for act, labels in zip(actions, x.get("actions", [])):
            if isinstance(act.get("label"), dict):
                act["label"] = {**act["label"], **labels}
        kw = (d["kw"] + " " + x.get("kw", "")).strip()
        fields = {"category": d["cat"], "context": d["ctx"], "keywords": kw, "question": q, "answer": a, "actions": actions}
        obj, created = HelpEntry.objects.get_or_create(key=d["key"], defaults=fields)
        if not created and update:
            for k, v in fields.items():
                setattr(obj, k, v)
            obj.save()
        n += 1
    return n
