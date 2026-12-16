"""Certificat « Partenaire Miel certifié » en PDF (A4 paysage), avec QR code de vérification."""
from io import BytesIO

import qrcode
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader

from events.services.pdf import _fonts, cjk_canvas

# Textes du certificat dans la langue de l'interface (français par défaut)
TEXTS = {
    "fr": {"title": "Partenaire Miel certifié", "to": "est décerné à", "done": "pour avoir réussi les {n} modules de formation à la plateforme Miel",
           "quiz": "(quiz validés à {p} % minimum).", "dates": "Délivré le {i} · valable jusqu'au {e}",
           "note": "Certification de l'utilisation de l'outil Miel. Ce n'est pas un diplôme ni un titre officiel.", "verify": "Vérifier ce certificat :", "no": "N°", "doc": "Certificat Miel"},
    "en": {"title": "Certified Miel Partner", "to": "is awarded to", "done": "for passing the {n} training modules on the Miel platform",
           "quiz": "(quizzes passed with at least {p} %).", "dates": "Issued on {i} · valid until {e}",
           "note": "Certifies use of the Miel tool. It is not a diploma or an official qualification.", "verify": "Verify this certificate:", "no": "No.", "doc": "Miel certificate"},
    "it": {"title": "Partner Miel certificato", "to": "è conferito a", "done": "per aver superato i {n} moduli di formazione sulla piattaforma Miel",
           "quiz": "(quiz superati con almeno il {p} %).", "dates": "Rilasciato il {i} · valido fino al {e}",
           "note": "Certificazione dell'uso dello strumento Miel. Non è un diploma né un titolo ufficiale.", "verify": "Verifica questo certificato:", "no": "N.", "doc": "Certificato Miel"},
    "ln": {"title": "Partenaire Miel certifié", "to": "epesami na", "done": "mpo alongi ba module {n} ya formation na plateforme Miel",
           "quiz": "(ba quiz elongi na {p} % to koleka).", "dates": "Epesami na {i} · ezali na nguya tii {e}",
           "note": "Certification ya kosalela esaleli Miel. Ezali diplôme te mpe titre ya Leta te.", "verify": "Tala certificat oyo :", "no": "N°", "doc": "Certificat Miel"},
    "zh": {"title": "Miel 认证合作伙伴", "to": "授予", "done": "以表彰其通过 Miel 平台全部 {n} 个培训模块",
           "quiz": "（测验成绩均不低于 {p} %）。", "dates": "颁发日期 {i} · 有效期至 {e}",
           "note": "Miel 工具使用认证。这不是文凭，也不是官方资格。", "verify": "验证此证书：", "no": "编号", "doc": "Miel 证书"},
    "sw": {"title": "Mshirika wa Miel Aliyethibitishwa", "to": "kimetolewa kwa", "done": "kwa kufaulu moduli {n} za mafunzo ya jukwaa la Miel",
           "quiz": "(majaribio yamefaulu kwa angalau {p} %).", "dates": "Kimetolewa {i} · halali hadi {e}",
           "note": "Cheti cha matumizi ya zana ya Miel. Si stashahada wala sifa rasmi.", "verify": "Thibitisha cheti hiki:", "no": "Na.", "doc": "Cheti cha Miel"},
    "ja": {"title": "Miel 認定パートナー", "to": "認定対象", "done": "Miel プラットフォームの全 {n} 研修モジュールに合格したことを認定します",
           "quiz": "（クイズはすべて {p} % 以上で合格）。", "dates": "発行日 {i} · 有効期限 {e}",
           "note": "Miel ツールの利用に関する認定です。学位や公的資格ではありません。", "verify": "この認定証を確認：", "no": "番号", "doc": "Miel 認定証"},
    "es": {"title": "Socio Miel certificado", "to": "se concede a", "done": "por haber superado los {n} módulos de formación de la plataforma Miel",
           "quiz": "(cuestionarios superados con un {p} % como mínimo).", "dates": "Expedido el {i} · válido hasta el {e}",
           "note": "Certificación del uso de la herramienta Miel. No es un diploma ni un título oficial.", "verify": "Verificar este certificado:", "no": "N.º", "doc": "Certificado Miel"},
    "pt": {"title": "Parceiro Miel certificado", "to": "é concedido a", "done": "por ter concluído os {n} módulos de formação da plataforma Miel",
           "quiz": "(quizzes aprovados com no mínimo {p} %).", "dates": "Emitido em {i} · válido até {e}",
           "note": "Certificação do uso da ferramenta Miel. Não é um diploma nem um título oficial.", "verify": "Verificar este certificado:", "no": "Nº", "doc": "Certificado Miel"},
}
DATE_FMT = {"zh": "%Y/%m/%d", "ja": "%Y/%m/%d"}

HONEY = colors.HexColor("#c98a1c")
INK = colors.HexColor("#2b2118")
MUTED = colors.HexColor("#7a6a58")


def render_certificate(cert, verify_url, lang="fr"):
    from events.academy_content import MODULES, PASS_SCORE
    _fonts()
    T = TEXTS.get(lang, TEXTS["fr"])
    fmt = DATE_FMT.get(lang, "%d/%m/%Y")
    buf = BytesIO()
    W, H = landscape(A4)
    c = cjk_canvas(buf, pagesize=(W, H))  # police chinoise/japonaise automatique (textes et nom)
    c.setTitle(f"{T['doc']} {cert.number}")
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
    c.drawCentredString(W / 2, H - 7 * cm, T["title"])
    c.setFont("Sans", 12)
    c.setFillColor(MUTED)
    c.drawCentredString(W / 2, H - 8.3 * cm, T["to"])
    c.setFillColor(HONEY)
    c.setFont("Serif-Italic", 34)
    c.drawCentredString(W / 2, H - 10 * cm, cert.name)

    c.setFillColor(INK)
    c.setFont("Sans", 12)
    c.drawCentredString(W / 2, H - 11.5 * cm, T["done"].format(n=len(MODULES)))
    c.drawCentredString(W / 2, H - 12.2 * cm, T["quiz"].format(p=PASS_SCORE))
    c.setFont("Sans", 11)
    c.drawCentredString(W / 2, H - 13.6 * cm, T["dates"].format(i=cert.issued_at.strftime(fmt), e=cert.expires_at.strftime(fmt)))

    c.setFillColor(MUTED)
    c.setFont("Sans", 8.5)
    c.drawCentredString(W / 2, 2.3 * cm, T["note"])

    qr = qrcode.make(verify_url, box_size=6, border=1)
    img = BytesIO()
    qr.save(img, format="PNG")
    img.seek(0)
    size = 2.8 * cm
    c.drawImage(ImageReader(img), W - 2.2 * cm - size, 2.6 * cm, size, size)
    c.setFont("Sans", 8)
    c.drawRightString(W - 2.2 * cm, 2.25 * cm, f"{T['no']} {cert.number}")
    c.setFont("Sans", 7.5)
    c.drawString(2.2 * cm, 2.9 * cm, T["verify"])
    c.drawString(2.2 * cm, 2.55 * cm, verify_url)
    c.showPage()
    c.save()
    buf.seek(0)
    return buf
