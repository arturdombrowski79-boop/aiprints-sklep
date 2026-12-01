#!/usr/bin/env python3
"""Szyld i oklejenie witryn pracowni AiPrints.pl (Okrężna 98B).
Każdy element = osobny PDF w skali 1:1 (mm). WARIANT=kaseton|akryl dla szyldu."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'teczki'))
import importlib
gen = importlib.import_module('teczka-a4')
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics

RICH = (0.60, 0.40, 0.40, 1.0); PAPER = (0, 0, 0, 0); K = (0, 0, 0, 1)
IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'teczki', 'img') + '/'
OUT = '/tmp/szyld/out/'
IMGD = os.environ.get('IMGD', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'img') + '/'); os.makedirs(OUT, exist_ok=True)
TAG = ['PREZENTY · DRUK', 'GRAWER · FINE ART']

def T(c, s, x, y, f, z, col, **kw): return gen.text(c, s, x, y, f, z, col, **kw)

def fit(s, font, width, track=0):
    w1 = pdfmetrics.stringWidth(s, font, 100) / mm + track * (len(s) - 1) / mm
    return 100 * width / w1

def cover(c, path, x0, y0, w, h, fy=0.5, fx=0.5):
    ir = ImageReader(path); iw, ih = ir.getSize()
    s = max(w / iw, h / ih); dw, dh = iw * s, ih * s
    c.saveState(); p = c.beginPath(); p.rect(x0*mm, y0*mm, w*mm, h*mm); c.clipPath(p, stroke=0, fill=0)
    c.drawImage(ir, (x0 - (dw - w) * fx)*mm, (y0 - (dh - h) * fy)*mm, dw*mm, dh*mm)
    c.restoreState()

def sign(variant, out):
    """Szyld 1650×1000 mm. kaseton: czarne lico, świecące litery; akryl: przezroczysta płyta, czarne litery."""
    W, H = 1650, 1000
    c = canvas.Canvas(out, pagesize=(W*mm, H*mm))
    if variant == 'kaseton' and KOLOR:
        bg, fg, sq_k = PAPER, K, K
        c.setFillColorCMYK(*bg); c.rect(0, 0, W*mm, H*mm, fill=1, stroke=0)
    elif variant == 'kaseton':
        bg, fg, sq_k = RICH, PAPER, PAPER
        c.setFillColorCMYK(*bg); c.rect(0, 0, W*mm, H*mm, fill=1, stroke=0)
    else:
        bg, fg, sq_k = None, K, K
    gen.WHITE = fg
    gen.SQCOL['#050505'] = sq_k
    LW = 1250
    hh = gen.logo_box(c, (W - LW) / 2, H - 140, LW, word=fg)
    # hasło w dwóch liniach, ten sam rozmiar
    z = min(fit(TAG[0], 'ITs', 1000, 0), fit(TAG[1], 'ITs', 1000, 0))
    y = H - 140 - hh - 150
    lead = z * 0.3528 * 1.25
    for i, s in enumerate(TAG):
        T(c, s, W / 2, y - i * lead, 'ITs', z, fg, anchor='c', track=z * 0.06)
    if variant == 'kaseton':
        gen.stripe(c, 60, 50, W - 50, h=14, gap=6)
    c.showPage(); c.save()
    return z

B = 0   # spad (mm) – ustawiany przy eksporcie do druku
KOLOR = os.environ.get('MOTYW', 'kolor') == 'kolor'   # kolorowa wersja (białe tło, pola C/M/Y)
FG = K if KOLOR else PAPER

def page(out, w, h, bg=None):
    c = canvas.Canvas(out, pagesize=((w + 2*B)*mm, (h + 2*B)*mm))
    c.translate(B*mm, B*mm)
    c.setFillColorCMYK(*(bg or (PAPER if KOLOR else RICH))); c.rect(-B*mm, -B*mm, (w + 2*B)*mm, (h + 2*B)*mm, fill=1, stroke=0)
    return c

def door(out, w, h, img, title, sub, fy=0.5, col=None):
    """Szyba drzwi (folia OWV): górna część zdjęcie, dół w kolorze (C/M/Y) z napisem."""
    bg = col if KOLOR else RICH
    fgc = K if (KOLOR and col == gen.Y_) else PAPER
    c = page(out, w, h, bg)
    gen.WHITE = fgc; gen.SQCOL['#050505'] = fgc
    ph = h * 0.52
    cover(c, img if img.startswith('/') else IMG + img, -B, h - ph, w + 2*B, ph + B, fy=fy)
    L = 70
    y = h - ph - 120
    zt = min(min(fit(t, 'IS', w - 2*L) for t in title), 360)
    lt = zt * 0.3528 * 0.95
    for i, s in enumerate(title):
        T(c, s, L, y - i * lt, 'IS', zt, fgc)
    y2 = y - (len(title) - 1) * lt - 90
    zs = min(fit(t, 'IT', w - 2*L) for t in sub)
    for i, s in enumerate(sub):
        T(c, s, L, y2 - i * zs * 0.3528 * 1.4, 'IT', zs, fgc if KOLOR else (0.20, 0.14, 0.14, 0.38))
    # kontakt na dole szyby
    zc = fit('609 040 274', 'ITs', w - 2*L - 105)
    cap = zc * 0.3528 * 0.72; ic = cap * 1.15
    for i, (k_, t_) in enumerate([('www', 'aiprints.pl'), ('tel', '609 040 274')]):
        yy = 300 - i * cap * 1.9
        gen.icon(c, k_, L, yy - (ic - cap) / 2, ic, fgc); T(c, t_, L + ic + 30, yy, 'ITs', zc, fgc)
    if not KOLOR: gen.stripe(c, 60, -B, w + B, h=14, gap=6)
    c.showPage(); c.save()

def transom(out, w, h, kind):
    c = page(out, w, h)
    gen.WHITE = FG; gen.SQCOL['#050505'] = FG
    if kind == 'logo':
        LW = w - 180
        lh = (gen.LY1 - gen.LY0) * (LW * 1000 / (gen.LX1 - gen.LX0)) / 1000
        gen.logo_box(c, 90, h / 2 + lh / 2, LW, word=FG)
    else:
        s = kind
        z = min(fit(s, 'ITs', w - 160, 0), 260)
        T(c, s, w / 2, h / 2 - z * 0.3528 * 0.36, 'ITs', z, FG, anchor='c')
    if KOLOR: gen.stripe(c, -B, -B, w + B, h=10, gap=5)
    c.showPage(); c.save()

def band(out, w, h, s):
    c = page(out, w, h)
    for i, col in enumerate([gen.C_, gen.M_, gen.Y_]):
        c.setFillColorCMYK(*col); c.rect((60 + i * 40)*mm, (h/2 - 15)*mm, 30*mm, 30*mm, fill=1, stroke=0)
    x0 = 60 + 3*40 + 40
    z = min(fit(s, 'ITs', w - x0 - 60), 210)
    T(c, s, x0, h / 2 - z * 0.3528 * 0.36, 'ITs', z, FG)
    c.showPage(); c.save()

if __name__ == '__main__':
    B = float(os.environ.get('BLEED', 0)); OUT = os.environ.get('OUTDIR', OUT); os.makedirs(OUT, exist_ok=True)
    print(sign('kaseton', OUT + 'szyld-kaseton.pdf'))
    sign('akryl', OUT + 'szyld-akryl.pdf')
    door(OUT + 'drzwi-lewe.pdf', 820, 1850, IMGD + 'drzwi_k9.jpg', ['Prezenty', 'ze zdjęciem'],
         ['Kryształy 3D, grawer na drewnie,', 'metalu i łupku, lampki LED.'], col=gen.M_)
    door(OUT + 'drzwi-srodek.pdf', 850, 1850, IMGD + 'drzwi_fineart.jpg', ['Fine art', 'i odbitki'],
         ['Druk pigmentowy na papierach', 'bawełnianych, odbitki od ręki.'], col=gen.C_)
    door(OUT + 'drzwi-prawe.pdf', 850, 1850, IMGD + 'drzwi_wielko.jpg', ['Druk', 'wielkoformatowy'],
         ['Płótna, plakaty, fototapety,', 'szyldy, naklejki i folie.'], col=gen.Y_)
    transom(OUT + 'naswietle-lewe.pdf', 990, 585, 'logo')
    transom(OUT + 'naswietle-srodek.pdf', 990, 380, 'PRACOWNIA DRUKU')
    transom(OUT + 'naswietle-prawe.pdf', 990, 400, 'DRUK 3D · LASER · UV')
    for n in (1, 2):
        band(OUT + f'pasek-okno-{n}.pdf', 1760, 140, 'DRUK 3D NA ZAMÓWIENIE  ·  ZAJRZYJ DO ŚRODKA')
    print('ok')
