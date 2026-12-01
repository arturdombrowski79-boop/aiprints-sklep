#!/usr/bin/env python3
"""Wizytówka 90×50 mm (+2 mm spadu = 94×54) do printnet: str. 1 przód (czarny, logo + piksele), str. 2 tył (jasny, dane + QR vCard)."""
import os, sys, segno
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
gen = importlib.import_module(os.environ.get('GENMOD', 'teczka-a4'))
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm

W, H = 94.0, 54.0          # z 2 mm spadu; linia cięcia: 2–92 × 2–52
NAME = os.environ.get('NAME', 'Artur Dombrowski')
ROLE = os.environ.get('ROLE', 'Pracownia druku i personalizacji')
DARK = (0.60, 0.40, 0.40, 1.0); PAPER = (0, 0, 0, 0); K = (0, 0, 0, 1)
VCARD = ('MECARD:N:Dombrowski,Artur;ORG:AiPrints.pl;TEL:+48609040274;EMAIL:kontakt@aiprints.pl;'
         'URL:https://aiprints.pl;ADR:ul. Okrężna 98B,41-500 Chorzów;;')

def theme(dark):
    if dark: gen.BLACK, gen.WHITE, gen.GREY = DARK, PAPER, (0.20, 0.14, 0.14, 0.38)
    else:    gen.BLACK, gen.WHITE, gen.GREY = PAPER, K, (0, 0, 0, 0.68)

def T(c, s, x, y, f, size, col=None, **kw): return gen.text(c, s, x, y, f, size, col or gen.WHITE, **kw)


def icon(c, kind, x, y, s, col):
    """Ikonka liniowa s×s mm, lewy dolny róg (x,y)."""
    c.saveState(); c.setStrokeColorCMYK(*col); c.setFillColorCMYK(*col)
    c.setLineWidth(0.22*mm); c.setLineJoin(1); c.setLineCap(1)
    X = lambda u: (x + u*s)*mm; Y = lambda v: (y + v*s)*mm
    if kind == 'tel':      # smartfon
        c.roundRect(X(0.24), Y(0.0), 0.52*s*mm, 1.0*s*mm, 0.1*s*mm, stroke=1, fill=0)
        c.line(X(0.42), Y(0.13), X(0.58), Y(0.13))
    elif kind == 'mail':   # koperta
        c.roundRect(X(0.0), Y(0.14), 1.0*s*mm, 0.72*s*mm, 0.06*s*mm, stroke=1, fill=0)
        p = c.beginPath(); p.moveTo(X(0.02), Y(0.84)); p.lineTo(X(0.5), Y(0.46)); p.lineTo(X(0.98), Y(0.84)); c.drawPath(p, stroke=1, fill=0)
    elif kind == 'www':    # glob
        c.circle(X(0.5), Y(0.5), 0.5*s*mm, stroke=1, fill=0)
        c.ellipse(X(0.3), Y(0.0), X(0.7), Y(1.0), stroke=1, fill=0)
        c.line(X(0.0), Y(0.5), X(1.0), Y(0.5))
    elif kind == 'pin':    # pinezka mapy
        p = c.beginPath(); p.moveTo(X(0.5), Y(0.0))
        p.curveTo(X(0.32), Y(0.28), X(0.12), Y(0.45), X(0.12), Y(0.64))
        p.curveTo(X(0.12), Y(0.86), X(0.29), Y(1.0), X(0.5), Y(1.0))
        p.curveTo(X(0.71), Y(1.0), X(0.88), Y(0.86), X(0.88), Y(0.64))
        p.curveTo(X(0.88), Y(0.45), X(0.68), Y(0.28), X(0.5), Y(0.0)); p.close()
        c.drawPath(p, stroke=1, fill=0)
        c.circle(X(0.5), Y(0.64), 0.14*s*mm, stroke=1, fill=0)
    c.restoreState()

def front(c):
    theme(True)
    c.setFillColorCMYK(*gen.BLACK); c.rect(0, 0, W*mm, H*mm, fill=1, stroke=0)
    LW = 52; L = 9; TOP = 37
    gen.logo_box(c, L, TOP, LW)
    k = LW / (gen.LX1 - gen.LX0); sx = L + (280 - gen.LX0) * k
    gen.trail(c, [(sx + 11, TOP - 1.5, 0.9), (sx + 14, TOP + 0.5, 1.1), (sx + 16.5, TOP - 1.8, 0.9), (sx + 19, TOP + 2.2, 1.4),
                  (sx + 23, TOP + 0.4, 1.2), (sx + 26, TOP + 4.6, 1.9), (sx + 31, TOP + 2.4, 1.5), (sx + 34, TOP + 7.5, 2.5),
                  (sx + 40, TOP + 5, 2.1), (sx + 44, TOP + 11, 3.3), (sx + 51, TOP + 8.6, 2.8), (sx + 54, TOP + 15, 4.3)])
    T(c, 'PREZENTY · DRUK · GRAWER · FINE ART', L, 12.2, 'ITs', 5.6, gen.GREY, track=0.6)
    gen.stripe(c, 4.2, 0, W, h=0.9, gap=0.35)

def back(c):
    theme(False)
    L = 8
    T(c, NAME, L, 40.5, 'IS', 13.5)
    T(c, ROLE, L, 35.6, 'IT', 6.4, gen.GREY)
    y = 28; IX = L + 4.2; ic = 2.5
    rows = [('tel', '609 040 274', 'ITs', 8.6, gen.WHITE, 0), ('mail', 'kontakt@aiprints.pl', 'IT', 7.2, gen.WHITE, 4.7),
            ('www', 'aiprints.pl', 'ITs', 7.2, gen.WHITE, 8.9), ('pin', 'ul. Okrężna 98B, 41-500 Chorzów', 'IT', 6.4, gen.GREY, 13.1)]
    for kind, txt, f, z, col, dy in rows:
        icon(c, kind, L, y - dy - 0.25, ic, gen.WHITE)
        T(c, txt, IX, y - dy, f, z, col)
    qs = 17.5; qx = 92 - 6 - qs; qy = 52 - 7 - qs
    gen.qr(c, VCARD, qx, qy, qs, pad=1.2)
    T(c, 'zapisz kontakt', qx + qs/2, qy - 3.2, 'IT', 5.2, gen.GREY, anchor='c')
    gen.socials(c, L, 5.6, 2.6, fs=6.2)
    # kwadraciki z logo jako akcent przy nazwisku
    for i, col in enumerate([(1,0,0,0), (0,1,0,0), (0,0,1,0)]):
        c.setFillColorCMYK(*col); c.rect((L + i*2.1)*mm, 45.6*mm, 1.5*mm, 1.5*mm, fill=1, stroke=0)

def build(out):
    c = canvas.Canvas(out, pagesize=(W*mm, H*mm)); c.setTitle('Wizytówka AiPrints.pl')
    front(c); c.showPage(); back(c); c.showPage(); c.save()

build('/tmp/teczka/wizytowka-raw.pdf'); print('ok')
