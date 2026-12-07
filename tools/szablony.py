#!/usr/bin/env python3
"""Szablony PDF do druku online (wizytówki, ulotki) – wymiar netto + 2 mm spadu,
linia cięcia, strefa bezpieczna 3 mm. Wynik: public/pliki/szablony/<slug>-<format>.pdf
Użycie: python3 tools/szablony.py"""
import json, os
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pdfmetrics.registerFont(TTFont('DV', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('DVB', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
D = json.load(open(os.path.join(ROOT, 'data/druk-online.json'), encoding='utf-8'))
OUT = os.path.join(ROOT, 'public/pliki/szablony')
os.makedirs(OUT, exist_ok=True)
SAFE = 3

def page(c, w, h, s, title, side):
    W, H = w + 2 * s, h + 2 * s
    # spad – jasnoczerwony pas
    c.setFillColorRGB(1, .85, .85); c.rect(0, 0, W * mm, H * mm, 0, 1)
    c.setFillColorRGB(1, 1, 1); c.rect(s * mm, s * mm, w * mm, h * mm, 0, 1)
    # linia cięcia
    c.setStrokeColorRGB(0, 0, 0); c.setLineWidth(.4); c.setDash()
    c.rect(s * mm, s * mm, w * mm, h * mm, 1, 0)
    # strefa bezpieczna
    c.setStrokeColorRGB(0, .55, .85); c.setDash(2, 2)
    c.rect((s + SAFE) * mm, (s + SAFE) * mm, (w - 2 * SAFE) * mm, (h - 2 * SAFE) * mm, 1, 0)
    c.setDash()
    lines = (f'Format netto {w}×{h} mm, plik {W}×{H} mm (spad {s} mm)',
             'czerwone pole = spad (tło przeciągnij aż do krawędzi pliku)',
             'czarna linia = cięcie · niebieska = strefa bezpieczna (teksty, logo)',
             'Zapisz jako PDF, CMYK, 300 dpi, fonty na krzywych.',
             'Usuń ten opis i linie przed wysłaniem.')
    fs = 9
    while fs > 3 and max(pdfmetrics.stringWidth(t, 'DV', fs) for t in lines) > (w - 2 * SAFE - 4) * mm: fs -= .25
    cx = W / 2 * mm; y = H / 2 * mm + fs * 2.2
    c.setFillColorRGB(.2, .2, .2); c.setFont('DVB', fs * 1.2)
    c.drawCentredString(cx, y, f'{title} – {side}'); y -= fs * 1.9
    c.setFont('DV', fs)
    for t in lines:
        c.drawCentredString(cx, y, t); y -= fs * 1.35
    c.setFillColorRGB(.55, .55, .55); c.setFont('DV', max(4, fs * .7))
    c.drawCentredString(cx, (s + SAFE + 1.5) * mm, 'aiprints.pl – szablon do druku')
    c.showPage()

for slug, P in D['products'].items():
    tpl = P.get('tpl')
    if not tpl: continue
    s = P.get('spad', 2)
    for f, (w, h) in tpl.items():
        fn = os.path.join(OUT, f'{slug}-{f.lower()}.pdf')
        c = canvas.Canvas(fn, pagesize=((w + 2 * s) * mm, (h + 2 * s) * mm))
        c.setTitle(f"Szablon {P.get('name', slug)} {f} – AiPrints.pl"); c.setAuthor('AiPrints.pl')
        for side in ('przód', 'tył'):
            page(c, w, h, s, P.get('name', slug).split(' –')[0], side)
        c.save(); print(fn)
