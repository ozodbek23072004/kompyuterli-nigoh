# Kompyuterli nigoh

Kompyuter grafikasi va tegishli amaliy/laboratoriya ishlari toʻplami.

## Tuzilma

| Papka | Mavzu |
|-------|-------|
| `Hemis_1/` | Affin almashtirishlar (2.6–23 tenglama) — dastur va hisobot |
| `...` | keyingi amaliyotlar shu yerga qoʻshiladi |

## Hemis_1

- `affine_transform.py` — 6 ta affin almashtirish (ayniy, masshtab, burilish,
  koʻchirish, vertikal skos, gorizontal skos) va 3 ta interpolatsiya usuli
  (nearest, bilinear, bicubic).
- `build_report.py` / `build_pdf.py` — hisobotni `.docx` va `.pdf` koʻrinishida
  yaratadi.
- `make_terminal.py` — terminal skrinshotlarini chizadi.
- `hisobot_affin_almashtirishlar.docx` / `.pdf` — tayyor hisobot.
- `natijalar/` — har bir almashtirishning natija rasmlari.
- `rasmlar/` — boshlangʻich tasvirlar va terminal skrinshotlari.

### Ishga tushirish

```bash
cd Hemis_1
python3 affine_transform.py     # natijalarni yaratadi
python3 build_report.py         # .docx hisobot
python3 build_pdf.py            # .pdf hisobot
```