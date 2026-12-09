"""Direct vidéo : on n'accepte que les liens de quelques services connus, et on fabrique nous-mêmes l'adresse
d'intégration (jamais l'adresse collée telle quelle dans un iframe)."""
import re
from urllib.parse import parse_qs, quote, urlparse

YT_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")


def live_embed(url, autoplay=False, muted=False):
    """Lien YouTube (vidéo ou direct), Vimeo ou Facebook → adresse d'intégration sûre, ou None si refusé."""
    if not url:
        return None
    try:
        u = urlparse(url.strip())
    except ValueError:
        return None
    if u.scheme not in ("http", "https"):
        return None
    host = (u.hostname or "").lower().removeprefix("www.").removeprefix("m.")
    flags = []
    if host in ("youtube.com", "youtu.be", "youtube-nocookie.com"):
        vid = None
        if host == "youtu.be":
            vid = u.path.strip("/").split("/")[0]
        elif u.path == "/watch":
            vid = (parse_qs(u.query).get("v") or [None])[0]
        else:
            m = re.match(r"^/(?:live|embed|shorts)/([^/?#]+)", u.path)
            vid = m.group(1) if m else None
        if not vid or not YT_ID.match(vid):
            return None
        flags = (["autoplay=1"] if autoplay else []) + (["mute=1"] if muted else []) + ["rel=0", "playsinline=1"]
        return f"https://www.youtube-nocookie.com/embed/{vid}?" + "&".join(flags)
    if host in ("vimeo.com", "player.vimeo.com"):
        m = re.search(r"/(?:video/|event/)?(\d{5,12})", u.path)
        if not m:
            return None
        flags = (["autoplay=1"] if autoplay else []) + (["muted=1"] if muted else [])
        kind = "event" if "/event/" in u.path else "video"
        base = f"https://vimeo.com/event/{m.group(1)}/embed" if kind == "event" else f"https://player.vimeo.com/video/{m.group(1)}"
        return base + ("?" + "&".join(flags) if flags else "")
    if host in ("facebook.com", "fb.watch"):
        if host == "facebook.com" and not re.search(r"/(videos|watch|live)", u.path + "?" + u.query):
            return None
        flags = (["autoplay=1"] if autoplay else []) + (["mute=1"] if muted else [])
        return "https://www.facebook.com/plugins/video.php?href=" + quote(url.strip(), safe="") + ("&" + "&".join(flags) if flags else "")
    return None


def provider(url):
    e = live_embed(url) or ""
    return "youtube" if "youtube" in e else "vimeo" if "vimeo" in e else "facebook" if "facebook" in e else ""
