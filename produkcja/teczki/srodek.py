#!/usr/bin/env python3
"""Środek teczek A4 i A5 (druk dwustronny) – strona 2 PDF, widok od środka (lustro szablonu).
Odwrócone kolory: czarna teczka -> jasny środek, jasna teczka -> czarny środek. Motyw: fine art."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
gen = importlib.import_module('teczka-a4')
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics

IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'img', 'fa1_cmyk.jpg')
INSIDE_DARK = gen.LIGHT              # jasna teczka (LIGHT) -> ciemny środek; czarna -> jasny
if INSIDE_DARK:
    BG, FG, MUTE = (0.60, 0.40, 0.40, 1.0), (0, 0, 0, 0), (0.20, 0.14, 0.14, 0.38)
else:
    BG, FG, MUTE = (0, 0, 0, 0), (0, 0, 0, 1), (0, 0, 0, 0.68)
gen.WHITE = FG; gen.BLACK = BG; gen.GREY = MUTE   # trail() bierze kolory z modułu

CARE = ['Trzymaj z dala od bezpośredniego słońca, wilgoci i źródeł ciepła.',
        'Wydruk fine art chwytaj za brzegi, najlepiej w bawełnianych rękawiczkach.',
        'Do oprawy wybierz szkło z filtrem UV i passe-partout – wydruk nie przylgnie do szyby.',
        'Przechowuj płasko, w teczce lub pudełku – nie zwijaj ciasno.']

def T(c, s, x, y, font, size, col=None, **kw):
    return gen.text(c, s, x, y, font, size, col or FG, **kw)

def image_cover(c, x0, y0, w, h):
    """Wstaw zdjęcie przycięte do prostokąta (cover)."""
    ir = ImageReader(IMG); iw, ih = ir.getSize()
    s = max(w / iw, h / ih)
    dw, dh = iw * s, ih * s
    c.saveState(); p = c.beginPath(); p.rect(x0*mm, y0*mm, w*mm, h*mm); c.clipPath(p, stroke=0, fill=0)
    c.drawImage(ir, (x0 - (dw - w) / 2)*mm, (y0 - (dh - h) / 2)*mm, dw*mm, dh*mm)
    c.restoreState()

def finetext(c, X, top, k, width):
    """Blok tekstu fine art; k – skala (A4 = 1)."""
    T(c, 'FINE ART · GICLÉE · DRUK PIGMENTOWY', X, top, 'ITs', 8.6*k, MUTE, track=1.2*k)
    T(c, 'Wydruki, które zostają na lata.', X, top - 14*k, 'IS', 31*k)
    body = ['Drukujemy pigmentami na Epsonie SureColor P9500, na bawełnianych',
            'papierach Hahnemühle i ImPrime. Fotografie, grafiki i reprodukcje',
            'w jakości galeryjnej – od A4 do 111 cm szerokości.']
    for i, s in enumerate(body):
        T(c, s, X, top - 26*k - i*6*k, 'IT', 10.6*k, MUTE)
    y = top - 56*k
    T(c, 'Jak dbać o wydruk', X, y, 'IS', 19*k)
    for i, s in enumerate(CARE):
        yy = y - 10*k - i*7*k
        c.setFillColorCMYK(*[(1,0,0,0),(0,1,0,0),(0,0,1,0),FG][i])
        c.rect(X*mm, (yy + 0.5*k)*mm, 2.6*k*mm, 2.6*k*mm, fill=1, stroke=0)
        T(c, s, X + 6*k, yy, 'IT', 10*k)
    return y - 10*k - 4*7*k

def a4(out):
    W, H = 521.0, 364.0
    c = canvas.Canvas(out, pagesize=(W*mm, H*mm))
    c.setFillColorCMYK(*BG); c.rect(0, 0, W*mm, H*mm, fill=1, stroke=0)
    # lewy panel = wnętrze przodu: x 6.7–221.6 (krawędź cięcia z lewej, zgięcie 221.6), y 50.6–353.6
    image_cover(c, 0, 214, 218.5, 150)
    X = 24
    end = finetext(c, X, 198, 1.0, 180)
    gen.stripe(c, 70, 0, 218.6)
    T(c, 'Cennik papierów i formatów:', X, 59, 'IT', 9.5, MUTE)
    T(c, 'aiprints.pl/dla-fotografow', X + 47, 59, 'ITs', 9.5)
    # prawy panel = wnętrze tyłu: widoczne x 226.9–~370 (dalej skrzydełko), y ~96–353.6 (niżej kieszeń)
    RX = 242
    T(c, 'Masz zdjęcie, które zasługuje', RX, 318, 'IS', 22)
    T(c, 'na więcej niż ekran telefonu?', RX, 308, 'IS', 22, MUTE)
    T(c, 'Odbitki, powiększenia i wydruki fine art –', RX, 296, 'IT', 9.6, MUTE)
    T(c, 'na miejscu w Chorzowie albo z wysyłką.', RX, 290.6, 'IT', 9.6, MUTE)
    gen.trail(c, [(248, 150, 4), (258, 160, 5), (270, 150, 4), (280, 168, 7), (296, 158, 5), (306, 180, 9),
                  (326, 168, 7), (336, 196, 11), (358, 182, 9)])
    c.showPage(); c.save()

def a5(out):
    W, H = 375.0, 304.0
    c = canvas.Canvas(out, pagesize=(W*mm, H*mm))
    c.setFillColorCMYK(*BG); c.rect(0, 0, W*mm, H*mm, fill=1, stroke=0)
    # wnętrze klapy (pierwsze po otwarciu): x 2–157 (cięcie z lewej, zgięcie 157), y 44.5–259.5
    image_cover(c, 0, 168, 154, 136)
    X = 28   # omijamy wycięcie na palec (x 18–23, y 137–167)
    finetext(c, X, 156, 0.66, 120)
    gen.stripe(c, 58, 0, 154, h=2.0, gap=0.7)
    T(c, 'Cennik papierów:', X, 49.5, 'IT', 7, MUTE)
    T(c, 'aiprints.pl/dla-fotografow', X + 21.5, 49.5, 'ITs', 7)
    # wnętrze środka pod klapkami: widoczne przy zamkniętych klapkach x 164–272, y 80–223
    RX = 172
    T(c, 'Masz zdjęcie, które zasługuje', RX, 206, 'IS', 15)
    T(c, 'na więcej niż ekran telefonu?', RX, 199, 'IS', 15, MUTE)
    T(c, 'Odbitki, powiększenia i wydruki fine art –', RX, 190.5, 'IT', 7.4, MUTE)
    T(c, 'na miejscu w Chorzowie albo z wysyłką.', RX, 186.3, 'IT', 7.4, MUTE)
    gen.trail(c, [(176, 104, 3), (184, 111, 3.6), (192, 104, 3), (200, 117, 5), (212, 110, 4), (220, 127, 6.5),
                  (234, 118, 5), (243, 138, 8), (260, 128, 6.5)])
    c.showPage(); c.save()

sfx = '-jasna' if gen.LIGHT else ''
a4(f'/tmp/teczka/srodek-A4{sfx}-raw.pdf')
a5(f'/tmp/teczka/srodek-A5{sfx}-raw.pdf')
print('ok')
