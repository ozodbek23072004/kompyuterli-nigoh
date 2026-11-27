#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hisobotni PDF ko'rinishida yaratadi (reportlab orqali)."""

import os
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image,
                                Table, TableStyle, Preformatted, PageBreak,
                                KeepTogether)

from build_report import CODE_MATRICES, CODE_INTERP, CODE_WARP

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "natijalar")
IMG_DIR = os.path.join(BASE, "rasmlar")
PDF = os.path.join(BASE, "hisobot_affin_almashtirishlar.pdf")

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_M = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

pdfmetrics.registerFont(TTFont("DV", FONT))
pdfmetrics.registerFont(TTFont("DV-B", FONT_B))
pdfmetrics.registerFont(TTFont("DV-M", FONT_M))
pdfmetrics.registerFontFamily("DV", normal="DV", bold="DV-B")

MARGIN = 2 * cm
PAGE_W, PAGE_H = A4
USABLE = PAGE_W - 2 * MARGIN

# --------------------------- uslublar --------------------------------------
s_title = ParagraphStyle("t", fontName="DV-B", fontSize=20, leading=25,
                         alignment=TA_CENTER, spaceAfter=6)
s_sub = ParagraphStyle("sub", fontName="DV-B", fontSize=12.5, leading=17,
                       alignment=TA_CENTER, spaceAfter=14)
s_h1 = ParagraphStyle("h1", fontName="DV-B", fontSize=14.5, leading=19,
                      spaceBefore=14, spaceAfter=6, textColor=colors.HexColor("#1a3d6d"))
s_h2 = ParagraphStyle("h2", fontName="DV-B", fontSize=12, leading=16,
                      spaceBefore=10, spaceAfter=4, textColor=colors.HexColor("#24507f"))
s_body = ParagraphStyle("b", fontName="DV", fontSize=11, leading=15.5,
                        alignment=TA_JUSTIFY, spaceAfter=6)
s_bullet = ParagraphStyle("bul", parent=s_body, leftIndent=14, bulletIndent=2,
                          spaceAfter=4)
s_cap = ParagraphStyle("cap", fontName="DV", fontSize=8.5, leading=11,
                       alignment=TA_CENTER, textColor=colors.HexColor("#555555"),
                       spaceBefore=2, spaceAfter=10)
s_code_t = ParagraphStyle("ct", fontName="DV-B", fontSize=9.5, leading=12,
                          spaceBefore=6, spaceAfter=2)
s_code = ParagraphStyle("code", fontName="DV-M", fontSize=7.6, leading=9.8)
s_thead = ParagraphStyle("th", fontName="DV-B", fontSize=9.5, leading=12)
s_tcell = ParagraphStyle("tc", fontName="DV", fontSize=9.5, leading=12)
s_tmono = ParagraphStyle("tm", fontName="DV-M", fontSize=8, leading=10.5)


def P(text, style=s_body):
    return Paragraph(text, style)


def code_block(code, title=None):
    story = []
    if title:
        story.append(P(escape(title), s_code_t))
    pre = Preformatted(code, s_code)
    t = Table([[pre]], colWidths=[USABLE])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F4F4F4")),
        ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#B0B0B0")),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(t)
    story.append(Spacer(1, 8))
    return story


def pic(path, width_cm, cap=None):
    res = []
    if os.path.exists(path):
        img = Image(path)
        maxw = width_cm * cm
        ratio = img.imageHeight / float(img.imageWidth)
        img.drawWidth = maxw
        img.drawHeight = maxw * ratio
        if img.drawHeight > 20 * cm:          # sahifaga sig'sin
            img.drawHeight = 20 * cm
            img.drawWidth = img.drawHeight / ratio
        img.hAlign = "CENTER"
        res.append(img)
    if cap:
        res.append(P(escape(cap), s_cap))
    return res


# --------------------------- hujjat ----------------------------------------
def build():
    doc = SimpleDocTemplate(PDF, pagesize=A4,
                            leftMargin=MARGIN, rightMargin=MARGIN,
                            topMargin=1.8 * cm, bottomMargin=1.8 * cm,
                            title="Affin almashtirishlar — hisobot",
                            author="Ozodbek To'xtayev")

    S = []
    S.append(P("Mustaqil taʼlim hisoboti", s_title))
    S.append(P("Mavzu: Affin almashtirishlar (2.6–23 tenglama asosida)<br/>"
               "Fan: Kompyuter grafikasi", s_sub))

    # 1
    S.append(P("1. Vazifa", s_h1))
    S.append(P(escape(
        "Jadvalda keltirilgan amallarni bajaruvchi dastur tuzilsin. Amallar "
        "tasvirlar qoʻllanilsin. Interpolatsiya usullari ham qoʻllansin.")))
    S.append(P(escape(
        "Dastur tasvirga oltita affin almashtirishni qoʻllaydi: ayniy "
        "almashtirish, masshtabni oʻzgartirish, burilish, parallel koʻchirish, "
        "vertikal skos va gorizontal skos.")))

    # 2
    S.append(P("2. Nazariy qism", s_h1))
    S.append(P(escape(
        "Affin almashtirish nuqta koordinatalarini 3×3 matritsa T yordamida "
        "qayta hisoblaydi. Nuqta satr-vektor koʻrinishida yoziladi va "
        "[x′ y′ 1] = [v w 1] · T qoidasi boʻyicha akslantiriladi.")))

    rows = [
        ("Ayniy", "[1 0 0 / 0 1 0 / 0 0 1]", "x = v,  y = w"),
        ("Masshtab", "[cx 0 0 / 0 cy 0 / 0 0 1]", "x = cx·v,  y = cy·w"),
        ("Burilish", "[cos sin 0 / −sin cos 0 / 0 0 1]",
         "x = v·cosθ − w·sinθ<br/>y = v·sinθ + w·cosθ"),
        ("Parallel koʻchirish", "[1 0 0 / 0 1 0 / tx ty 1]", "x = v + tx,  y = w + ty"),
        ("Vertikal skos", "[1 0 0 / sx 1 0 / 0 0 1]", "x = v + sx·w,  y = w"),
        ("Gorizontal skos", "[1 sy 0 / 0 1 0 / 0 0 1]", "x = v,  y = sy·v + w"),
    ]
    data = [[P("Almashtirish", s_thead), P("Matritsa T", s_thead),
             P("Formula", s_thead)]]
    for n, m, f in rows:
        data.append([P(escape(n), s_tcell), P(escape(m), s_tmono),
                     P(f, s_tcell)])
    tbl = Table(data, colWidths=[3.6 * cm, 6.2 * cm, USABLE - 9.8 * cm])
    tbl.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#9aa7b5")),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dce6f1")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#f3f6fa")]),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ]))
    S.append(tbl)
    S.append(Spacer(1, 10))
    S.append(P(escape(
        "Dasturda teskari akslantirish (inverse mapping) usuli qoʻllaniladi: "
        "chiqish tasvirining har bir pikseli uchun M matritsaning teskarisi "
        "orqali kirish tasviridagi mos koordinata topiladi va u yerda "
        "interpolatsiya yordamida rang qiymati hisoblanadi.")))
    S.append(P(escape("Har bir almashtirish matritsasi alohida funksiya sifatida "
                      "amalga oshirilgan:")))
    S += code_block(CODE_MATRICES, "Dastur kodi — affin matritsalar")

    # 3
    S.append(P("3. Interpolyatsiya usullari", s_h1))
    for name, desc in [
        ("Nearest (eng yaqin qoʻshni)",
         "chiqish pikseliga eng yaqin kirish pikselining qiymati olinadi. Tez "
         "ishlaydi, lekin qiya chekkalarda zinapoyasimon artefaktlar hosil qiladi."),
        ("Bilinear (ikki chiziqli)",
         "atrofdagi 2×2 = 4 piksel qiymati masofaga qarab tortilgan holda "
         "oʻrtachalanadi. Natija silliqroq, lekin konturlar biroz xiralashadi."),
        ("Bicubic (bikubik, Catmull–Rom)",
         "atrofdagi 4×4 = 16 piksel Catmull–Rom yadrosi yordamida "
         "interpolatsiyalanadi. Eng silliq va aniq natija beradi."),
    ]:
        S.append(Paragraph("<b>" + escape(name) + " — </b>" + escape(desc),
                           s_bullet, bulletText="•"))
    S.append(Spacer(1, 4))
    S.append(P(escape("Bilinear va bikubik usullarning dasturiy amalga "
                      "oshirilishi:")))
    S += code_block(CODE_INTERP, "Dastur kodi — interpolatsiya")

    # 4
    S.append(P("4. Dastur natijalari", s_h1))
    S.append(P("Boshlangʻich tasvir (jadvaldagi “T” shakli):"))
    S += pic(os.path.join(IMG_DIR, "manba_T.png"), 6.0)

    names = [
        ("1_ayniy", "Ayniy almashtirish"),
        ("2_masshtab", "Masshtabni oʻzgartirish (cx = 0.6, cy = 1.4)"),
        ("3_burilish", "Burilish (θ = 30°)"),
        ("4_kochirish", "Parallel koʻchirish (tx = 60, ty = 40)"),
        ("5_vertikal_skos", "Vertikal skos (sx = 0.5)"),
        ("6_gorizontal_skos", "Gorizontal skos (sy = 0.5)"),
    ]
    for key, title in names:
        S.append(KeepTogether(
            [P("4." + key[0] + ". " + escape(title), s_h2)] +
            pic(os.path.join(OUT, f"{key}_bilinear.png"), 7.0,
                title + " — interpolatsiya: bilinear")))

    # 5
    S.append(PageBreak())
    S.append(P("5. Dasturni ishga tushirish", s_h1))
    S.append(P(escape(
        "Almashtirishning markaziy qismi — teskari akslantirish va "
        "interpolatsiyani bajaruvchi warp() funksiyasi:")))
    S += code_block(CODE_WARP, "Dastur kodi — warp() funksiyasi")
    S.append(P(escape(
        "Dastur quyidagi buyruq bilan ishga tushiriladi va barcha oltita "
        "almashtirishni uchta interpolatsiya usulida hisoblab saqlaydi:")))
    S += pic(os.path.join(IMG_DIR, "terminal_1_run.png"), 15.5,
             "1-rasm. python3 affine_transform.py buyrugʻining chiqishi")
    S.append(P(escape(
        "Olingan natijalar hamda hisobotning yaratilishi quyidagi "
        "skrinshotda koʻrsatilgan:")))
    S += pic(os.path.join(IMG_DIR, "terminal_2_results.png"), 16.0,
             "2-rasm. natijalar roʻyxati va hisobotni yaratish")

    # 6
    S.append(P("6. Interpolyatsiya usullarini taqqoslash", s_h1))
    S.append(P(escape(
        "Bir xil almashtirish (masshtab ×4 va 25° burilish) turli "
        "interpolyatsiya usullari bilan bajarilgan. Farq nozik detallarda "
        "(ingichka chiziqlar, aylana konturlari) yaqqol seziladi:")))
    for method, note in [("nearest", "Nearest — chekkalar pogʻonasimon"),
                         ("bilinear", "Bilinear — yumshoqroq, biroz xira"),
                         ("bicubic", "Bicubic — eng silliq va aniq")]:
        S.append(KeepTogether(
            pic(os.path.join(OUT, f"tqqoslash_{method}.png"), 8.5, note)))

    # 7
    S.append(P("7. Xulosa", s_h1))
    S.append(P(escape(
        "Dastur affin almashtirishlarning barcha olti turini va uchta "
        "interpolyatsiya usulini muvaffaqiyatli amalga oshirdi:")))
    for t in ["Nearest usuli eng tez, lekin sifati past (zinapoyasimon chekkalar).",
              "Bilinear usuli tezlik va sifat oʻrtasida yaxshi muvozanat beradi.",
              "Bicubic usuli eng yuqori sifatni taʼminlaydi."]:
        S.append(Paragraph(escape(t), s_bullet, bulletText="•"))
    S.append(Spacer(1, 6))
    S.append(P(escape(
        "Shunday qilib, sifat muhim boʻlgan hollarda bicubic, tezlik muhim "
        "boʻlgan hollarda esa nearest usulidan foydalanish maqsadga muvofiqdir.")))

    def footer(canvas, doc_):
        canvas.saveState()
        canvas.setFont("DV", 8)
        canvas.setFillColor(colors.HexColor("#888888"))
        canvas.drawCentredString(PAGE_W / 2, 1.0 * cm,
                                 f"— {doc_.page} —")
        canvas.restoreState()

    doc.build(S, onFirstPage=footer, onLaterPages=footer)
    print("PDF saqlandi:", PDF)


if __name__ == "__main__":
    build()