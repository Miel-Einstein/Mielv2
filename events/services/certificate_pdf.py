"""Certificat « Partenaire Miel certifié » en PDF (A4 paysage), avec QR code de vérification."""
from io import BytesIO

import qrcode
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

from events.services.pdf import _fonts

HONEY = colors.HexColor("#c98a1c")
INK = colors.HexColor("#2b2118")
MUTED = colors.HexColor("#7a6a58")


def render_certificate(cert, verify_url):
    _fonts()
    buf = BytesIO()
    W, H = landscape(A4)
    c = canvas.Canvas(buf, pagesize=(W, H))
    c.setTitle(f"Certificat Miel {cert.number}")
    c.setFillColor(colors.HexColor("#fbf6ec"))
    c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setStrokeColor(HONEY)
    c.setLineWidth(3)
    c.rect(1.2 * cm, 1.2 * cm, W - 2.4 * cm, H - 2.4 * cm)
    c.setLineWidth(0.8)
    c.rect(1.5 * cm, 1.5 * cm, W - 3 * cm, H - 3 * cm)

    c.setFillColor(HONEY)
    c.setFont("Serif-Italic", 30)
    c.drawCentredString(W / 2, H - 4 * cm, "Miel")
    c.setFillColor(MUTED)
    c.setFont("Sans", 10)
    c.drawCentredString(W / 2, H - 4.8 * cm, "MIEL ACADEMY")

    c.setFillColor(INK)
    c.setFont("Sans-Bold", 26)
    c.drawCentredString(W / 2, H - 7 * cm, "Partenaire Miel certifié")
    c.setFont("Sans", 12)
    c.setFillColor(MUTED)
    c.drawCentredString(W / 2, H - 8.3 * cm, "est décerné à")
    c.setFillColor(HONEY)
    c.setFont("Serif-Italic", 34)
    c.drawCentredString(W / 2, H - 10 * cm, cert.name)

    c.setFillColor(INK)
    c.setFont("Sans", 12)
    c.drawCentredString(W / 2, H - 11.5 * cm, "pour avoir réussi les 6 modules de formation à la plateforme Miel")
    c.drawCentredString(W / 2, H - 12.2 * cm, "(quiz validés à 80 % minimum).")
    c.setFont("Sans", 11)
    c.drawCentredString(W / 2, H - 13.6 * cm, f"Délivré le {cert.issued_at:%d/%m/%Y} · valable jusqu'au {cert.expires_at:%d/%m/%Y}")

    c.setFillColor(MUTED)
    c.setFont("Sans", 8.5)
    c.drawCentredString(W / 2, 2.3 * cm, "Certification de l'utilisation de l'outil Miel. Ce n'est pas un diplôme ni un titre officiel.")

    qr = qrcode.make(verify_url, box_size=6, border=1)
    img = BytesIO()
    qr.save(img, format="PNG")
    img.seek(0)
    size = 2.8 * cm
    c.drawImage(ImageReader(img), W - 2.2 * cm - size, 2.6 * cm, size, size)
    c.setFont("Sans", 8)
    c.drawRightString(W - 2.2 * cm, 2.25 * cm, f"N° {cert.number}")
    c.setFont("Sans", 7.5)
    c.drawString(2.2 * cm, 2.9 * cm, "Vérifier ce certificat :")
    c.drawString(2.2 * cm, 2.55 * cm, verify_url)
    c.showPage()
    c.save()
    buf.seek(0)
    return buf
