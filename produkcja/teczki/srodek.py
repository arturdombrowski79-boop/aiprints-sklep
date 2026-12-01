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

def image_cover(c, x0, y0, w, h, path=None):
    """Wstaw zdjęcie przycięte do prostokąta (cover)."""
    ir = ImageReader(path or IMG); iw, ih = ir.getSize()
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

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'img')
TILES = [('fa1', 'Fine art i odbitki zdjęć'), ('g_laser', 'Prezenty z grawerem'), ('k9_para', 'Prezenty ze zdjęciem'),
         ('g_wielko', 'Płótna, plakaty, fototapety'), ('g_szyld', 'Naklejki, szyldy, oznakowanie'), ('g_recepcja', 'Druk firmowy i reklama')]
GENERIC_CARE = ['Zdjęcia i wydruki trzymaj z dala od słońca i wilgoci.',
                'Chwytaj za brzegi – odciski palców zostają na powierzchni.',
                'Do oprawy wybierz szkło z filtrem UV i passe-partout.',
                'Przechowuj płasko – choćby w tej teczce.']

def services(c, X, top, k, colw, gap, tileh):
    """Siatka 2×3 prawdziwych zdjęć z pracowni z podpisami. Zwraca y dolnej krawędzi."""
    T(c, 'PRACOWNIA AIPRINTS.PL · CHORZÓW', X, top, 'ITs', 8.6*k, MUTE, track=1.2*k)
    T(c, 'Jedna pracownia – wszystko na miejscu.', X, top - 13*k, 'IS', 27*k)
    T(c, 'Od odbitki 10×15 po szyld na budynek. Zobacz, co jeszcze dla Ciebie zrobimy.', X, top - 22*k, 'IT', 10*k, MUTE)
    y = top - 30*k
    for i, (img, cap) in enumerate(TILES):
        col, row = i % 2, i // 2
        x = X + col * (colw + gap)
        yt = y - row * (tileh + 11*k) - tileh
        image_cover(c, x, yt, colw, tileh, os.path.join(D, img + '_cmyk.jpg'))
        c.setFillColorCMYK(*[(1,0,0,0),(0,1,0,0),(0,0,1,0),FG,(1,0,0,0),(0,1,0,0)][i])
        c.rect(x*mm, (yt - 5.6*k)*mm, 2.4*k*mm, 2.4*k*mm, fill=1, stroke=0)
        T(c, cap, x + 4.4*k, yt - 5.6*k, 'ITs', 9.4*k)
    return y - 3 * (tileh + 11*k)

def care(c, X, top, k):
    T(c, 'Jak dbać o zdjęcia i wydruki', X, top, 'IS', 17*k)
    for i, s in enumerate(GENERIC_CARE):
        yy = top - 9*k - i*6.4*k
        c.setFillColorCMYK(*[(1,0,0,0),(0,1,0,0),(0,0,1,0),FG][i])
        c.rect(X*mm, (yy + 0.5*k)*mm, 2.4*k*mm, 2.4*k*mm, fill=1, stroke=0)
        T(c, s, X + 5.5*k, yy, 'IT', 9.6*k, MUTE)

def a4(out):
    W, H = 521.0, 364.0
    c = canvas.Canvas(out, pagesize=(W*mm, H*mm))
    c.setFillColorCMYK(*BG); c.rect(0, 0, W*mm, H*mm, fill=1, stroke=0)
    # lewy panel = wnętrze przodu: x 6.7–221.6 (krawędź cięcia z lewej, zgięcie 221.6), y 50.6–353.6
    # lewy panel = wnętrze przodu: x 6.7–221.6, y 50.6–353.6 – usługi ze zdjęciami z pracowni
    X = 22
    services(c, X, 334, 1.0, 85, 8, 62)
    gen.stripe(c, 70, 0, 218.6)
    T(c, 'Wszystkie produkty i ceny:', X, 59, 'IT', 9.5, MUTE)
    T(c, 'aiprints.pl', X + 43, 59, 'ITs', 9.5)
    # prawy panel = wnętrze tyłu: widoczne x 226.9–~370, y ~96–353.6
    RX = 242
    # sentencja zamiast porad (uwaga Artura 1.12)
    for i, (t, col) in enumerate([('„Rzecz staje się wyjątkowa,', FG), ('kiedy nosi czyjeś imię,', FG), ('zdjęcie albo wspomnienie.”', MUTE)]):
        T(c, t, RX, 322 - i * 10.5, 'IS', 24, col)
    for i, col in enumerate([(1,0,0,0), (0,1,0,0), (0,0,1,0)]):
        c.setFillColorCMYK(*col); c.rect((RX + i*3.2)*mm, 285.5*mm, 2.2*mm, 2.2*mm, fill=1, stroke=0)
    T(c, 'pracownia AiPrints.pl', RX + 11, 285.6, 'IT', 9.6, MUTE)
    T(c, 'Dla firm i instytucji', RX, 262, 'IS', 17)
    for i, t in enumerate(['Wycena w 24 h, faktura VAT, rabaty ilościowe.',
                           'Szkoły, kluby, wspólnoty, salony i biura.']):
        T(c, t, RX, 253 - i*6.4, 'IT', 9.6, MUTE)
    T(c, 'firmy@aiprints.pl', RX, 234.2, 'ITs', 9.6)
    gen.trail(c, [(248, 150, 4), (258, 160, 5), (270, 150, 4), (280, 168, 7), (296, 158, 5), (306, 180, 9),
                  (326, 168, 7), (336, 196, 11), (358, 182, 9)])
    c.showPage(); c.save()

def a5(out):
    W, H = 375.0, 304.0
    c = canvas.Canvas(out, pagesize=(W*mm, H*mm))
    import clip5; c.saveState(); clip5.clip_blue(c, mirror=True)   # nadruk tylko do niebieskiej linii (lustro)
    c.setFillColorCMYK(*BG); c.rect(0, 0, W*mm, H*mm, fill=1, stroke=0)
    # wnętrze klapy (pierwsze po otwarciu): x 2–157 (cięcie z lewej, zgięcie 157), y 44.5–259.5
    # A5 = teczka pod fine art. Wnętrze klapy: x 2–157 (cięcie z lewej, zgięcie 157), y 44.5–259.5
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
