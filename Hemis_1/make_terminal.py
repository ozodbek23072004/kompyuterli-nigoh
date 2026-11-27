#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Terminal skrinshotlarini (PNG) real buyruq chiqishi asosida chizadi."""

import subprocess
import os
from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
BASE = os.path.dirname(os.path.abspath(__file__))
SHOT_DIR = os.path.join(BASE, "rasmlar")

BG = (30, 30, 30)
BAR = (52, 52, 54)
GREEN = (78, 201, 160)
BLUE = (86, 156, 214)
WHITE = (229, 229, 229)
GRAY = (200, 200, 200)
CYAN = (86, 220, 230)
YELLOW = (220, 220, 120)


def prompt(cmd):
    """Kali uslubidagi prompt + buyruq segmentlari."""
    return [("ozodbek@kali", GREEN), (":~/Hemis_1$ ", BLUE), (cmd, WHITE)]


def run(cmd):
    """Buyruqni ishga tushirib, chiqish satrlarini qaytaradi."""
    try:
        out = subprocess.run(cmd, shell=True, cwd=BASE, capture_output=True,
                             text=True, timeout=120).stdout
    except Exception as e:  # noqa
        out = str(e)
    return out.rstrip("\n").split("\n") if out.strip() else []


def render(lines, out_path, title="ozodbek@kali: ~/Hemis_1"):
    fs = 15
    f = ImageFont.truetype(FONT, fs)
    ft = ImageFont.truetype(FONT, 13)
    lh = int(fs * 1.55)
    pad = 18
    bar = 34

    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    widths = []
    for segs in lines:
        widths.append(sum(tmp.textlength(t, font=f) for t, _ in segs))
    maxw = max(widths) if widths else 100
    W = int(maxw) + pad * 2
    H = bar + pad * 2 + lh * max(1, len(lines))

    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, bar], fill=BAR)
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([12 + i * 20, bar // 2 - 6, 24 + i * 20, bar // 2 + 6], fill=c)
    d.text((W // 2, bar // 2), title, font=ft, fill=(190, 190, 190),
           anchor="mm")

    y = bar + pad
    for segs in lines:
        x = pad
        for text, color in segs:
            d.text((x, y), text, font=f, fill=color)
            x += d.textlength(text, font=f)
        y += lh
    img.save(out_path)
    print("Saqlandi:", out_path)


def main():
    os.makedirs(SHOT_DIR, exist_ok=True)

    # --- 1-skrin: dasturni ishga tushirish ---
    lines = [prompt("python3 affine_transform.py")]
    for ln in run("python3 affine_transform.py"):
        color = CYAN if ln.startswith("===") else GRAY
        lines.append([(ln, color)])
    lines.append(prompt(""))
    render(lines, os.path.join(SHOT_DIR, "terminal_1_run.png"),
           "ozodbek@kali: ~/Hemis_1")

    # --- 2-skrin: natijalarni tekshirish ---
    lines = [prompt("ls -1 natijalar/")]
    for ln in run("ls -1 natijalar/"):
        lines.append([(ln, GRAY)])
    lines.append(prompt("python3 build_report.py"))
    for ln in run("python3 build_report.py"):
        lines.append([(ln, YELLOW)])
    lines.append(prompt(""))
    render(lines, os.path.join(SHOT_DIR, "terminal_2_results.png"),
           "ozodbek@kali: ~/Hemis_1")


if __name__ == "__main__":
    main()