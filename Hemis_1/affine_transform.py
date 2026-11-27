#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Affin almashtirishlar (Tablica 2.2, tenglama 2.6-23).

Dastur tasvirga quyidagi 6 ta amalni bajaradi:
  1. Tojdjestvennoe preobrazovanie   - Ayniy almashtirish
  2. Izmenenie masshtaba             - Masshtabni ozgartirish
  3. Povorot                         - Burilish
  4. Parallelnyj perenos (sdvig)     - Parallel kochirish
  5. Vertikalnyj skos                - Vertikal skos
  6. Gorizontalnyj skos              - Gorizontal skos

Nuqtalar satr-vektor konvensiyasida ishlanadi:  [x' y' 1] = [v w 1] * M
Resampling teskari akslantirish (inverse mapping) orqali bajariladi va uchta
interpolyatsiya usuli qollaniladi: nearest, bilinear, bicubic.
"""

import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
IN_DIR = os.path.join(BASE, "rasmlar")
OUT_DIR = os.path.join(BASE, "natijalar")


# ---------------------------------------------------------------------------
# 1. Affin matritsalar (jadvaldagi formulalar boyicha)
# ---------------------------------------------------------------------------
def M_identity():
    """T [1 0 0 / 0 1 0 / 0 0 1]  ->  x = v,  y = w"""
    return np.eye(3, dtype=np.float64)


def M_scale(cx, cy):
    """T [cx 0 0 / 0 cy 0 / 0 0 1]  ->  x = cx*v,  y = cy*w"""
    return np.array([[cx, 0.0, 0.0],
                     [0.0, cy, 0.0],
                     [0.0, 0.0, 1.0]])


def M_rotate(deg):
    """T [cos sin 0 / -sin cos 0 / 0 0 1]
       ->  x = v*cos - w*sin,  y = v*sin + w*cos"""
    a = np.deg2rad(deg)
    c, s = np.cos(a), np.sin(a)
    return np.array([[c,  s, 0.0],
                     [-s, c, 0.0],
                     [0.0, 0.0, 1.0]])


def M_translate(tx, ty):
    """T [1 0 0 / 0 1 0 / tx ty 1]  ->  x = v + tx,  y = w + ty"""
    return np.array([[1.0, 0.0, 0.0],
                     [0.0, 1.0, 0.0],
                     [tx,  ty,  1.0]])


def M_vertical_skew(sx):
    """T [1 0 0 / sx 1 0 / 0 0 1]  ->  x = v + sx*w,  y = w"""
    return np.array([[1.0, 0.0, 0.0],
                     [sx,  1.0, 0.0],
                     [0.0, 0.0, 1.0]])


def M_horizontal_skew(sy):
    """T [1 sy 0 / 0 1 0 / 0 0 1]  ->  x = v,  y = sy*v + w"""
    return np.array([[1.0, sy,  0.0],
                     [0.0, 1.0, 0.0],
                     [0.0, 0.0, 1.0]])


def around_center(M, cx, cy):
    """Matritsani tasvir markaziga nisbatan qollash uchun qayta hisoblash:
       M' = T(-cx,-cy) * M * T(cx,cy)"""
    return M_translate(-cx, -cy) @ M @ M_translate(cx, cy)


# ---------------------------------------------------------------------------
# 2. Interpolyatsiya yadrolari
# ---------------------------------------------------------------------------
def _catmull_rom(t, k):
    """Catmull-Rom (bicubic) vazn funksiyasi, tap k = -1,0,1,2 uchun."""
    if k == -1:
        return 0.5 * (-t ** 3 + 2 * t ** 2 - t)
    if k == 0:
        return 0.5 * (3 * t ** 3 - 5 * t ** 2 + 2)
    if k == 1:
        return 0.5 * (-3 * t ** 3 + 4 * t ** 2 + t)
    return 0.5 * (t ** 3 - t ** 2)


def _fetch(img, xi, yi, fill):
    """Butun indekslar boyicha namunani olish (chegaradan tashqarisi - fill)."""
    h, w = img.shape[:2]
    valid = (xi >= 0) & (xi < w) & (yi >= 0) & (yi < h)
    xc = np.clip(xi, 0, w - 1)
    yc = np.clip(yi, 0, h - 1)
    vals = img[yc, xc].astype(np.float64)
    if vals.ndim == 2:
        vals = vals[..., None]
    vals[~valid] = np.asarray(fill, dtype=np.float64)
    return vals


def sample_nearest(img, sx, sy, fill):
    return _fetch(img, np.rint(sx).astype(np.int64),
                  np.rint(sy).astype(np.int64), fill)


def sample_bilinear(img, sx, sy, fill):
    x0 = np.floor(sx).astype(np.int64)
    y0 = np.floor(sy).astype(np.int64)
    dx = (sx - x0)[..., None]
    dy = (sy - y0)[..., None]
    a = _fetch(img, x0,     y0,     fill)
    b = _fetch(img, x0 + 1, y0,     fill)
    c = _fetch(img, x0,     y0 + 1, fill)
    d = _fetch(img, x0 + 1, y0 + 1, fill)
    return ((1 - dx) * (1 - dy) * a + dx * (1 - dy) * b +
            (1 - dx) * dy * c + dx * dy * d)


def sample_bicubic(img, sx, sy, fill):
    x0 = np.floor(sx).astype(np.int64)
    y0 = np.floor(sy).astype(np.int64)
    dx = sx - x0
    dy = sy - y0
    acc = None
    for i, k in enumerate((-1, 0, 1, 2)):
        wx = _catmull_rom(dx, k)[..., None]
        for j, l in enumerate((-1, 0, 1, 2)):
            wy = _catmull_rom(dy, l)[..., None]
            val = _fetch(img, x0 + l, y0 + k, fill)
            term = (wx * wy) * val
            acc = term if acc is None else acc + term
    return acc


SAMPLERS = {
    "nearest": sample_nearest,
    "bilinear": sample_bilinear,
    "bicubic": sample_bicubic,
}


# ---------------------------------------------------------------------------
# 3. Affin almashtirish (teskari akslantirish + interpolyatsiya)
# ---------------------------------------------------------------------------
def warp(img, M, method="bilinear", fill=(255, 255, 255), canvas="auto"):
    """Tasvirni M matritsa boyicha aylantirib qayta namunalash.

    canvas="auto"  -> chiqish olchami akslangan chegara boyicha avtomatik
    canvas=(w,h)   -> qat'iy olcham (kochirishni yaqqol korsatish uchun)
    """
    h, w = img.shape[:2]

    if canvas == "auto":
        # kirish tasvirining 4 burchagini akslantirib, olchamni aniqlash
        corners = np.array([[0, 0, 1], [w - 1, 0, 1],
                            [0, h - 1, 1], [w - 1, h - 1, 1]],
                           dtype=np.float64)
        tc = corners @ M
        minx, miny = np.floor(tc[:, 0].min()), np.floor(tc[:, 1].min())
        maxx, maxy = np.ceil(tc[:, 0].max()), np.ceil(tc[:, 1].max())
        ow, oh = int(maxx - minx) + 1, int(maxy - miny) + 1
        x_axis, y_axis = np.arange(ow) + minx, np.arange(oh) + miny
    else:
        ow, oh = int(canvas[0]), int(canvas[1])
        x_axis, y_axis = np.arange(ow), np.arange(oh)

    # 2) chiqish piksel to'ri (to'g'ri akslantirish fazosida)
    X, Y = np.meshgrid(x_axis, y_axis)
    pts = np.stack([X.ravel(), Y.ravel(), np.ones(X.size)], axis=1)

    # 3) teskari akslantirish: chiqish -> kirish koordinatalari
    Minv = np.linalg.inv(M)
    src = pts @ Minv
    sx = src[:, 0].reshape(oh, ow)
    sy = src[:, 1].reshape(oh, ow)

    # 4) interpolyatsiya
    out = SAMPLERS[method](img, sx, sy, fill)
    out = np.clip(out, 0, 255).astype(np.uint8)
    if out.shape[2] == 1:
        out = out[:, :, 0]
    return out


# ---------------------------------------------------------------------------
# 4. Boshlang'ich tasvir ("T" shakli - jadvaldagi misol)
# ---------------------------------------------------------------------------
def make_source_image(size=300):
    """Jadvaldagi serifli 'T' shaklini chizamiz."""
    img = Image.new("L", (size, size), 255)
    d = ImageDraw.Draw(img)

    cx = size // 2
    bar_h = size * 0.10          # yuqori tayoqcha balandligi
    top = size * 0.12
    left = size * 0.15
    right = size * 0.85
    stem_w = size * 0.10
    serif = size * 0.08
    bottom = size * 0.86

    # yuqori gorizontal tayoqcha
    d.rectangle([left, top, right, top + bar_h], fill=0)
    # yuqori chekka seriflar
    d.rectangle([left, top, left + serif, top + bar_h * 1.8], fill=0)
    d.rectangle([right - serif, top, right, top + bar_h * 1.8], fill=0)
    # vertikal oyoq
    d.rectangle([cx - stem_w / 2, top, cx + stem_w / 2, bottom], fill=0)
    # pastki serif
    d.rectangle([cx - stem_w * 1.6, bottom - bar_h * 0.9,
                 cx + stem_w * 1.6, bottom], fill=0)
    return np.array(img)


def make_color_image(size=280):
    """Interpolyatsiya farqini korsatish uchun nozik detalli rangli tasvir:
    rangli shaxmat taxtasi + aylanalar + yupqa chiziqlar + gradient."""
    img = Image.new("RGB", (size, size), (255, 255, 255))
    d = ImageDraw.Draw(img)
    n = 14
    c = size // n
    for i in range(n):
        for j in range(n):
            if (i + j) % 2 == 0:
                d.rectangle([i * c, j * c, (i + 1) * c - 1, (j + 1) * c - 1],
                            fill=(30, 60, 120))
    # rangli aylanalar
    for k, col in enumerate([(220, 40, 40), (40, 180, 60), (250, 200, 20),
                             (140, 40, 200)]):
        r = size * (0.10 + 0.06 * k)
        cx = size * (0.25 + 0.16 * k)
        cy = size * (0.30 + 0.14 * (k % 2))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=3)
    # yupqa diagonal chiziqlar (nozik detal)
    for k in range(0, size, 6):
        d.line([(0, k), (k, 0)], fill=(0, 0, 0), width=1)
    return np.array(img)


def main():
    os.makedirs(IN_DIR, exist_ok=True)
    os.makedirs(OUT_DIR, exist_ok=True)

    gray = make_source_image(300)
    src = np.stack([gray] * 3, axis=-1)           # RGB (bir xil kanallar)
    Image.fromarray(src).save(os.path.join(IN_DIR, "manba_T.png"))

    h, w = src.shape[:2]
    cx, cy = w / 2.0, h / 2.0

    # ---- Jadvaldagi 6 ta almashtirish ----
    transforms = [
        ("1_ayniy",            "Ayniy almashtirish",            M_identity(),        "auto"),
        ("2_masshtab",         "Masshtab (cx=0.6, cy=1.4)",
         around_center(M_scale(0.6, 1.4), cx, cy), "auto"),
        ("3_burilish",         "Burilish (theta=30 gradus)",
         around_center(M_rotate(30), cx, cy), "auto"),
        ("4_kochirish",        "Parallel kochirish (tx=60, ty=40)",
         M_translate(60, 40), (w, h)),
        ("5_vertikal_skos",    "Vertikal skos (sx=0.5)",
         M_vertical_skew(0.5), "auto"),
        ("6_gorizontal_skos",  "Gorizontal skos (sy=0.5)",
         M_horizontal_skew(0.5), "auto"),
    ]

    print("=== Affin almashtirishlar ===")
    for key, title, M, cv in transforms:
        for method in ("nearest", "bilinear", "bicubic"):
            out = warp(src, M, method=method, canvas=cv)
            fn = os.path.join(OUT_DIR, f"{key}_{method}.png")
            Image.fromarray(out).save(fn)
        print(f"  {title:38s} -> {key}")

    # ---- Interpolyatsiyani solishtirish (rangli detalli tasvir, katta zoom) ----
    print("=== Interpolyatsiya taqqoslash ===")
    color = make_color_image(140)
    Image.fromarray(color).save(os.path.join(IN_DIR, "manba_rangli.png"))
    ch, cw = color.shape[:2]
    M_cmp = around_center(M_rotate(25) @ M_scale(4.0, 4.0), cw / 2, ch / 2)
    for method in ("nearest", "bilinear", "bicubic"):
        out = warp(color, M_cmp, method=method)
        Image.fromarray(out).save(
            os.path.join(OUT_DIR, f"tqqoslash_{method}.png"))
        print(f"  {method:10s} saqlandi")

    print("Tayyor. Natijalar:", OUT_DIR)


if __name__ == "__main__":
    main()
