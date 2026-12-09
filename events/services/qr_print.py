"""QR codes à imprimer : image PNG, et PDF avec une affiche A4 + 4 cartes de table A6 à découper."""
from io import BytesIO

import qrcode
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

from events.models import t
from events.services.pdf import _fonts

HONEY = colors.HexColor("#c98a1c")
INK = colors.HexColor("#2b2118")
MUTED = colors.HexColor("#7a6a58")

TARGETS = {
    "mur": {"route": "wall", "call": "Scannez pour laisser votre vœu", "sub": "Messages, photos et vidéos pour la fête",
            "file": "mur-des-voeux"},
    "invitation": {"route": "event_home", "call": "Scannez pour ouvrir l'invitation", "sub": "Répondre, voir le programme et le lieu",
                   "file": "invitation"},
}


def qr_image(url, box=12):
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=box, border=2)
    q.add_data(url)
    q.make(fit=True)
    return q.make_image(fill_color="#1a1310", back_color="white").convert("RGB")


def qr_png(url):
    buf = BytesIO()
    qr_image(url, box=20).save(buf, format="PNG")
    buf.seek(0)
    return buf


def _fit(c, text, font, size, max_w):
    while size > 9 and c.stringWidth(text, font, size) > max_w:
        size -= 1
    return size


def _block(c, cx, top, w, title, call, sub, url, img, qr_size, scale=1.0):
    """Titre, QR, phrase d'appel et adresse, centrés sur cx, en partant de top vers le bas."""
    s = _fit(c, title, "Serif-Italic", 34 * scale, w)
    c.setFillColor(HONEY)
    c.setFont("Serif-Italic", s)
    c.drawCentredString(cx, top - s, title)
    y = top - s - 0.8 * cm * scale - qr_size
    c.drawImage(img, cx - qr_size / 2, y, qr_size, qr_size)
    c.setFillColor(INK)
    s2 = _fit(c, call, "Sans-Bold", 20 * scale, w)
    c.setFont("Sans-Bold", s2)
    y -= 0.6 * cm * scale + s2
    c.drawCentredString(cx, y, call)
    c.setFillColor(MUTED)
    c.setFont("Sans", 11 * scale)
    y -= 0.55 * cm * scale + 4
    c.drawCentredString(cx, y, sub)
    c.setFont("Sans", 8.5 * scale)
    y -= 0.45 * cm * scale + 4
    c.drawCentredString(cx, y, url)


def qr_pdf(event, target, url):
    _fonts()
    info = TARGETS[target]
    title = t(event.title, "fr") or "Miel"
    pil = qr_image(url)
    raw = BytesIO()
    pil.save(raw, format="PNG")
    raw.seek(0)
    img = ImageReader(raw)
    W, H = A4
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    c.setTitle(f"QR {info['file']} · {title}")
    # Page 1 : affiche A4
    c.setStrokeColor(HONEY)
    c.setLineWidth(2)
    c.roundRect(1.2 * cm, 1.2 * cm, W - 2.4 * cm, H - 2.4 * cm, 18)
    _block(c, W / 2, H - 3 * cm, W - 4 * cm, title, info["call"], info["sub"], url, img, 12 * cm)
    c.setFillColor(MUTED)
    c.setFont("Sans", 8)
    c.drawCentredString(W / 2, 1.7 * cm, "Fait avec Miel")
    c.showPage()
    # Page 2 : 4 cartes de table A6 (à découper le long des pointillés)
    cw, ch = W / 2, H / 2
    for col in range(2):
        for row in range(2):
            x0, y0 = col * cw, row * ch
            _block(c, x0 + cw / 2, y0 + ch - 1.3 * cm, cw - 1.6 * cm, title, info["call"], info["sub"], url, img, 6.2 * cm, scale=0.62)
    c.setStrokeColor(colors.HexColor("#b9ab98"))
    c.setLineWidth(0.6)
    c.setDash(4, 4)
    c.line(W / 2, 0, W / 2, H)
    c.line(0, H / 2, W, H / 2)
    c.setDash()
    c.setFillColor(MUTED)
    c.setFont("Sans", 7)
    c.drawCentredString(W / 2, H / 2 + 3, "✂")
    c.showPage()
    c.save()
    buf.seek(0)
    return buf
