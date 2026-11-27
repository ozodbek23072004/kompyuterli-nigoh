#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Natijalar asosida hisobot (.docx) faylini yaratadi:
nazariya + dastur kodi + terminal skrinshotlari + natija rasmlari."""

import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "natijalar")
IMG = os.path.join(BASE, "rasmlar")
REPORT = os.path.join(BASE, "hisobot_affin_almashtirishlar.docx")


# ---------------------------------------------------------------------------
# Yordamchi funksiyalar
# ---------------------------------------------------------------------------
def add_img(doc, path, width_cm=8.5):
    if os.path.exists(path):
        doc.add_picture(path, width=Cm(width_cm))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    else:
        doc.add_paragraph(f"[rasm topilmadi: {path}]")


def caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.italic = True
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(0x55, 0x55, 0x55)


def add_code(doc, code, title=None):
    """Kod blokini monospaced shrift va kulrang fon bilan joylaydi."""
    if title:
        p = doc.add_paragraph()
        r = p.add_run(title)
        r.bold = True
        r.font.size = Pt(10)
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(2)

    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(2)
    pf.space_after = Pt(8)
    pf.line_spacing = 1.0

    pPr = p._p.get_or_add_pPr()
    # ramka
    pbdr = OxmlElement("w:pBdr")
    for edge in ("top", "left", "bottom", "right"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "4")
        e.set(qn("w:space"), "6")
        e.set(qn("w:color"), "B0B0B0")
        pbdr.append(e)
    pPr.append(pbdr)
    # fon rangi
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), "F4F4F4")
    pPr.append(shd)

    lines = code.rstrip("\n").split("\n")
    for i, line in enumerate(lines):
        run = p.add_run(line)
        run.font.name = "Consolas"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
        run.font.size = Pt(8.5)
        if i < len(lines) - 1:
            run.add_break()


# ---------------------------------------------------------------------------
# Hisobot
# ---------------------------------------------------------------------------
def build():
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(12)

    # --- Sarlavha ---
    t = doc.add_heading("Mustaqil taʼlim hisoboti", level=0)
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = sub.add_run("Mavzu: Affin almashtirishlar (2.6–23 tenglama asosida)\n"
                    "Fan: Kompyuter grafikasi")
    r.bold = True
    r.font.size = Pt(13)

    # --- 1. Vazifa ---
    doc.add_heading("1. Vazifa", level=1)
    doc.add_paragraph(
        "Jadvalda keltirilgan amallarni bajaruvchi dastur tuzilsin. Amallar "
        "tasvirlar qoʻllanilsin. Interpolatsiya usullari ham qoʻllansin.\n\n"
        "Dastur tasvirga quyidagi oltita affin almashtirishni qoʻllaydi: "
        "ayniy almashtirish, masshtabni oʻzgartirish, burilish, parallel "
        "koʻchirish, vertikal skos va gorizontal skos.")

    # --- 2. Nazariy qism ---
    doc.add_heading("2. Nazariy qism", level=1)
    doc.add_paragraph(
        "Affin almashtirish nuqta koordinatalarini 3×3 matritsa T yordamida "
        "qayta hisoblaydi. Nuqta satr-vektor koʻrinishida yoziladi va "
        "[x′ y′ 1] = [v w 1] · T qoidasi boʻyicha akslantiriladi. Quyidagi "
        "jadvalda har bir almashtirishning matritsasi va formulasi berilgan.")

    rows = [
        ("Ayniy",              "[1 0 0 / 0 1 0 / 0 0 1]",       "x = v,  y = w"),
        ("Masshtab",           "[cx 0 0 / 0 cy 0 / 0 0 1]",     "x = cx·v,  y = cy·w"),
        ("Burilish",           "[cos sin 0 / −sin cos 0 / 0 0 1]",
                               "x = v·cosθ − w·sinθ\ny = v·sinθ + w·cosθ"),
        ("Parallel koʻchirish","[1 0 0 / 0 1 0 / tx ty 1]",     "x = v + tx,  y = w + ty"),
        ("Vertikal skos",      "[1 0 0 / sx 1 0 / 0 0 1]",      "x = v + sx·w,  y = w"),
        ("Gorizontal skos",    "[1 sy 0 / 0 1 0 / 0 0 1]",      "x = v,  y = sy·v + w"),
    ]
    tbl = doc.add_table(rows=1, cols=3)
    tbl.style = "Light Grid Accent 1"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    hc = tbl.rows[0].cells
    hc[0].text, hc[1].text, hc[2].text = "Almashtirish", "Matritsa T", "Formula"
    for name, mat, formula in rows:
        c = tbl.add_row().cells
        c[0].text, c[1].text, c[2].text = name, mat, formula

    doc.add_paragraph()
    doc.add_paragraph(
        "Dasturda teskari akslantirish (inverse mapping) usuli qoʻllaniladi: "
        "chiqish tasvirining har bir pikseli uchun M matritsaning teskarisi "
        "orqali kirish tasviridagi mos koordinata topiladi va u yerda "
        "interpolatsiya yordamida rang (yorqinlik) qiymati hisoblanadi.")

    # ---- Kod 1: matritsalar ----
    doc.add_paragraph(
        "Har bir almashtirish matritsasi alohida funksiya sifatida "
        "amalga oshirilgan (affine_transform.py faylidan):")
    add_code(doc, CODE_MATRICES, "Dastur kodi — affin matritsalar")

    # --- 3. Interpolyatsiya usullari ---
    doc.add_heading("3. Interpolyatsiya usullari", level=1)
    for name, desc in [
        ("Nearest (eng yaqin qoʻshni)",
         "chiqish pikseliga eng yaqin kirish pikselining qiymati olinadi. "
         "Tez ishlaydi, lekin qiya chekkalarda zinapoyasimon (pogʻonasimon) "
         "artefaktlar hosil boʻladi."),
        ("Bilinear (ikki chiziqli)",
         "atrofdagi 2×2 = 4 piksel qiymati masofaga qarab tortilgan (weighted) "
         "holda oʻrtachalanadi. Natija silliqroq, lekin konturlar biroz "
         "xiralashadi."),
        ("Bicubic (bikubik, Catmull–Rom)",
         "atrofdagi 4×4 = 16 piksel Catmull–Rom yadrosi yordamida "
         "interpolatsiyalanadi. Eng silliq va aniq natija beradi, ammo "
         "hisoblash quvvati koʻproq talab qiladi."),
    ]:
        p = doc.add_paragraph(style="List Bullet")
        p.add_run(name + " — ").bold = True
        p.add_run(desc)

    doc.add_paragraph(
        "Quyida bilinear va bikubik usullarning dasturiy amalga oshirilishi "
        "keltirilgan:")
    add_code(doc, CODE_INTERP, "Dastur kodi — interpolatsiya")

    # --- 4. Dastur natijalari ---
    doc.add_heading("4. Dastur natijalari", level=1)
    doc.add_paragraph("Boshlangʻich tasvir (jadvaldagi “T” shakli):")
    add_img(doc, os.path.join(IMG, "manba_T.png"), 6.5)

    names = {
        "1_ayniy": "Ayniy almashtirish",
        "2_masshtab": "Masshtabni oʻzgartirish (cx = 0.6, cy = 1.4)",
        "3_burilish": "Burilish (θ = 30°)",
        "4_kochirish": "Parallel koʻchirish (tx = 60, ty = 40)",
        "5_vertikal_skos": "Vertikal skos (sx = 0.5)",
        "6_gorizontal_skos": "Gorizontal skos (sy = 0.5)",
    }
    for key, title in names.items():
        doc.add_heading("4." + key[0] + ". " + title, level=2)
        add_img(doc, os.path.join(OUT, f"{key}_bilinear.png"), 8.0)
        caption(doc, title + " — interpolatsiya: bilinear")

    # --- 5. Dastur kodi va ishga tushirish ---
    doc.add_heading("5. Dasturni ishga tushirish", level=1)
    doc.add_paragraph(
        "Almashtirishning markaziy qismi — teskari akslantirish va "
        "interpolatsiyani bajaruvchi warp() funksiyasi:")
    add_code(doc, CODE_WARP, "Dastur kodi — warp() funksiyasi")

    doc.add_paragraph(
        "Dastur quyidagi buyruq bilan ishga tushiriladi. Terminal bu "
        "buyruqni bajarib, barcha oltita almashtirishni uchta "
        "interpolatsiya usulida hisoblab, natijalarni saqlaydi:")
    add_img(doc, os.path.join(IMG, "terminal_1_run.png"), 15.5)
    caption(doc, "1-rasm. python3 affine_transform.py buyrugʻining chiqishi")

    doc.add_paragraph(
        "Olingan natijalar hamda hisobotning yaratilishi (build_report.py) "
        "quyidagi skrinshotda koʻrsatilgan:")
    add_img(doc, os.path.join(IMG, "terminal_2_results.png"), 15.5)
    caption(doc, "2-rasm. natijalar roʻyxati va hisobotni yaratish")

    # --- 6. Interpolyatsiyani taqqoslash ---
    doc.add_heading("6. Interpolyatsiya usullarini taqqoslash", level=1)
    doc.add_paragraph(
        "Quyida bir xil almashtirish (masshtab ×4 va 25° burilish) turli "
        "interpolyatsiya usullari bilan bajarilgan. Farq ayniqsa nozik "
        "detallarda (ingichka chiziqlar, aylana konturlari) yaqqol seziladi:")
    for method, note in [("nearest", "Nearest — chekkalar pogʻonasimon"),
                         ("bilinear", "Bilinear — yumshoqroq, biroz xira"),
                         ("bicubic", "Bicubic — eng silliq va aniq")]:
        add_img(doc, os.path.join(OUT, f"tqqoslash_{method}.png"), 9.0)
        caption(doc, note)

    # --- 7. Xulosa ---
    doc.add_heading("7. Xulosa", level=1)
    doc.add_paragraph(
        "Dastur affin almashtirishlarning barcha olti turini va uchta "
        "interpolyatsiya usulini muvaffaqiyatli amalga oshirdi. Tajriba "
        "natijalari quyidagilarni koʻrsatdi:\n"
        "• Nearest usuli eng tez, lekin sifati past (zinapoyasimon chekkalar).\n"
        "• Bilinear usuli tezlik va sifat oʻrtasida yaxshi muvozanat beradi.\n"
        "• Bicubic usuli eng yuqori sifatni taʼminlaydi.\n\n"
        "Shunday qilib, amalda sifat muhim boʻlgan hollarda bicubic, tezlik "
        "muhim boʻlgan hollarda esa nearest usulidan foydalanish maqsadga "
        "muvofiqdir.")

    doc.save(REPORT)
    print("Hisobot saqlandi:", REPORT)


# ---------------------------------------------------------------------------
# Kod parchasi (report ichiga joylanadi)
# ---------------------------------------------------------------------------
CODE_MATRICES = '''def M_rotate(deg):
    """T = [cos sin 0 / -sin cos 0 / 0 0 1]  ->  x = v*cos - w*sin"""
    a = np.deg2rad(deg); c, s = np.cos(a), np.sin(a)
    return np.array([[c, s, 0.0],
                     [-s, c, 0.0],
                     [0.0, 0.0, 1.0]])

def M_scale(cx, cy):
    return np.array([[cx, 0.0, 0.0],
                     [0.0, cy, 0.0],
                     [0.0, 0.0, 1.0]])

def M_translate(tx, ty):
    return np.array([[1.0, 0.0, 0.0],
                     [0.0, 1.0, 0.0],
                     [tx, ty, 1.0]])

def M_vertical_skew(sx):        # x = v + sx*w,  y = w
    return np.array([[1.0, 0.0, 0.0],
                     [sx,  1.0, 0.0],
                     [0.0, 0.0, 1.0]])

def M_horizontal_skew(sy):      # x = v,  y = sy*v + w
    return np.array([[1.0, sy,  0.0],
                     [0.0, 1.0, 0.0],
                     [0.0, 0.0, 1.0]])'''

CODE_INTERP = '''def sample_bilinear(img, sx, sy, fill):
    x0 = np.floor(sx).astype(np.int64)
    y0 = np.floor(sy).astype(np.int64)
    dx = (sx - x0)[..., None]
    dy = (sy - y0)[..., None]
    a = _fetch(img, x0,     y0,     fill)   # (i, j)
    b = _fetch(img, x0 + 1, y0,     fill)   # (i+1, j)
    c = _fetch(img, x0,     y0 + 1, fill)   # (i, j+1)
    d = _fetch(img, x0 + 1, y0 + 1, fill)   # (i+1, j+1)
    return ((1-dx)*(1-dy)*a + dx*(1-dy)*b +
            (1-dx)*dy*c     + dx*dy*d)

def _catmull_rom(t, k):        # bicubic yadro, k = -1, 0, 1, 2
    if k == -1: return 0.5*(-t**3 + 2*t**2 - t)
    if k ==  0: return 0.5*(3*t**3 - 5*t**2 + 2)
    if k ==  1: return 0.5*(-3*t**3 + 4*t**2 + t)
    return 0.5*(t**3 - t**2)'''

CODE_WARP = '''def warp(img, M, method="bilinear"):
    h, w = img.shape[:2]

    # 1) chiqish olchamini akslangan 4 burchak boyicha aniqlash
    corners = np.array([[0,0,1],[w-1,0,1],[0,h-1,1],[w-1,h-1,1]])
    tc = corners @ M
    ow, oh = int(tc[:,0].max()-tc[:,0].min())+1, \\
             int(tc[:,1].max()-tc[:,1].min())+1

    # 2) chiqish piksel to'ri
    X, Y = np.meshgrid(np.arange(ow), np.arange(oh))
    pts  = np.stack([X.ravel(), Y.ravel(), np.ones(X.size)], axis=1)

    # 3) teskari akslantirish: chiqish -> kirish koordinatalari
    src = pts @ np.linalg.inv(M)
    sx, sy = src[:,0].reshape(oh,ow), src[:,1].reshape(oh,ow)

    # 4) interpolyatsiya (nearest / bilinear / bicubic)
    out = SAMPLERS[method](img, sx, sy, (255,255,255))
    return np.clip(out, 0, 255).astype(np.uint8)'''


if __name__ == "__main__":
    build()
