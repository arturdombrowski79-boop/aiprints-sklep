#!/usr/bin/env python3
"""Ulotka A5 dwustronna (148×210 + 2 mm spadu) – wersje: prywatni / firmy.
Użycie: python3 ulotka.py prywatni|firmy out.pdf [--guides]
Przód: czarny (rich black), zdjęcie, hasło. Tył: biały – oferta z cenami „od”, kroki / atuty, QR, kontakt."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
gen = importlib.import_module('teczka-a4') if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'teczka-a4.py')) else importlib.import_module('gen')
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics

B = 2.0                      # spad
W, H = 148 + 2*B, 210 + 2*B  # strona PDF
L, R = B + 8, B + 148 - 8    # marginesy bezpieczne (8 mm od krawędzi cięcia)
RICH = (0.60, 0.40, 0.40, 1.0); PAPER = (0, 0, 0, 0); K = (0, 0, 0, 1)
DARK = dict(bg=RICH, fg=PAPER, mute=(0.20, 0.14, 0.14, 0.38))
LITE = dict(bg=PAPER, fg=K, mute=(0, 0, 0, 0.66))
IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'img')

V = {
 'prywatni': dict(
    img='k9_pies', qr='https://aiprints.pl/?utm_source=ulotka', qrlabel='aiprints.pl',
    kicker='PREZENTY · ZDJĘCIA · GRAWER · FINE ART',
    head=['Prezenty, które mają', 'w sobie Twoją historię.'],
    sub=['Zdjęcie, imię, data – zamieniamy je w kryształ,',
         'grawer na łupku i metalu albo obraz. Wszystko',
         'robimy sami, w pracowni w Chorzowie.'],
    title='Co dla Ciebie zrobimy',
    items=[('Kryształ 3D ze zdjęciem', 'od 229 zł'), ('Lampka LED z grawerem', 'od 89 zł'),
           ('Obraz na płótnie ze zdjęciem', 'od 99 zł'), ('Zdjęcie grawerowane na łupku', '99 zł'),
           ('Deska do krojenia z grawerem', '79 zł'), ('Nieśmiertelnik ze zdjęciem', 'od 69 zł'),
           ('Magnesy ze zdjęciami, 9 szt.', '29 zł'), ('Brelok akrylowy ze zdjęciem', '25 zł'),
           ('Odbitki zdjęć 10×15', 'od 1,20 zł'), ('Wydruk fine art na papierze bawełnianym', 'od 29 zł'),
           ('Fototapeta na wymiar', '79 zł/m²'), ('Gotowe prezenty z druku 3D', 'od 12 zł')],
    title2='Jak zamówić',
    steps=['Wybierz produkt na aiprints.pl albo przyjdź do pracowni.',
           'Wgraj zdjęcie lub tekst – przy personalizacji wyślemy projekt do akceptacji.',
           'Odbierz w Chorzowie albo zamów do Paczkomatu.'],
    mail='kontakt@aiprints.pl'),
 'firmy': dict(
    img='g_szyld', qr='https://aiprints.pl/dla-firm?utm_source=ulotka-firmy', qrlabel='aiprints.pl/dla-firm',
    kicker='DLA FIRM I INSTYTUCJI',
    head=['Reklama i druk dla firm', '– z jednej pracowni.'],
    sub=['Szyldy, oznakowanie, naklejki, banery, druk firmowy',
         'i gadżety z logo. Własne maszyny w Chorzowie,',
         'projekt do akceptacji, faktura VAT.'],
    title='Co robimy dla firm',
    items=[('Szyld z nazwą firmy', 'od 279 zł'), ('Tablice i tabliczki Dibond / PCV', 'od 49 zł'),
           ('Oznakowanie gabinetów i BHP', 'od 14,76 zł'), ('Naklejki wycinane z logo', 'od 49 zł'),
           ('Baner reklamowy z oczkami', 'od 69 zł/m²'), ('Roll-up ze stelażem i torbą', '349 zł'),
           ('Wizytówki 90×50, 100 szt.', 'od 31 zł'), ('Ulotki, 100 szt.', 'od 73 zł'),
           ('Tabliczka adresowa z akrylu na dystansach', '159 zł'), ('Koszulki firmowe z logo', 'od 49 zł'),
           ('Statuetki i nagrody ze zdjęciem', 'od 99 zł'), ('Folie i naklejki na witryny, montaż', 'wycena')],
    title2='Dlaczego z nami',
    steps=['Własne maszyny: druk wielkoformatowy, UV, ploter, laser, druk cyfrowy.',
           'Projekt do akceptacji przed produkcją – bez niespodzianek.',
           'Faktura VAT, rabaty od ilości, odbiór w Chorzowie albo wysyłka.'],
    mail='firmy@aiprints.pl'),
}

def T(c, s, x, y, font, size, col, **kw):
    return gen.text(c, s, x, y, font, size, col, **kw)

def cover(c, path, x0, y0, w, h, fy=0.5):
    ir = ImageReader(path); iw, ih = ir.getSize()
    s = max(w / iw, h / ih); dw, dh = iw * s, ih * s
    c.saveState(); p = c.beginPath(); p.rect(x0*mm, y0*mm, w*mm, h*mm); c.clipPath(p, stroke=0, fill=0)
    c.drawImage(ir, (x0 - (dw - w) / 2)*mm, (y0 - (dh - h) * fy)*mm, dw*mm, dh*mm)
    c.restoreState()

def setcols(t):
    gen.WHITE, gen.BLACK, gen.GREY = t['fg'], t['bg'], t['mute']

def front(c, v):
    t = DARK; setcols(t)
    c.setFillColorCMYK(*t['bg']); c.rect(0, 0, W*mm, H*mm, fill=1, stroke=0)
    # logo + adres
    gen.logo_box(c, L, H - B - 9, 44, word=t['fg'])
    T(c, 'Chorzów · ul. Okrężna 98B', R, H - B - 15.5, 'IT', 7.6, t['mute'], anchor='r')
    # zdjęcie (do spadu)
    y_img0, y_img1 = 86, H - B - 26
    cover(c, os.path.join(IMG, v['img'] + '_cmyk.jpg'), 0, y_img0, W, y_img1 - y_img0)
    # piksele wysypujące się ze zdjęcia
    gen.trail(c, [(R - 2, y_img0 - 4, 3.2), (R - 8, y_img0 - 7.5, 2.4), (R - 3.5, y_img0 - 11, 1.8),
                  (R - 12, y_img0 - 12.5, 1.4), (R - 6.5, y_img0 - 16, 1.1)])
    # hasło
    T(c, v['kicker'], L, 76, 'ITs', 7.4, t['mute'], track=1.1)
    T(c, v['head'][0], L, 64.5, 'IS', 27, t['fg'])
    T(c, v['head'][1], L, 54, 'IS', 27, t['fg'])
    for i, s in enumerate(v['sub']):
        T(c, s, L, 43 - i*5.2, 'IT', 9.6, t['mute'])
    # pasek CMY u dołu (do spadu) + www/telefon nad nim
    gen.stripe(c, B, 0, W, h=2.4, gap=0.8)          # żółty do spadu
    c.setFillColorCMYK(*gen.Y_); c.rect(0, 0, W*mm, (B + 1)*mm, fill=1, stroke=0)
    gen.icon(c, 'www', L, 17.6, 4.4, t['fg']); T(c, 'aiprints.pl', L + 6.6, 18, 'ITb', 15, t['fg'])
    w_ = T(c, '609 040 274', R, 18, 'ITb', 15, t['fg'], anchor='r')
    gen.icon(c, 'tel', R - w_ - 6.4, 17.4, 4.8, t['fg'])

def back(c, v):
    t = LITE; setcols(t)
    c.setFillColorCMYK(*t['bg']); c.rect(0, 0, W*mm, H*mm, fill=1, stroke=0)
    gen.stripe(c, H - B - 8.8, 0, W, h=2.4, gap=0.8)   # pasek u góry, niebieski do spadu
    c.setFillColorCMYK(*gen.C_); c.rect(0, (H - B - 1)*mm, W*mm, (B + 1)*mm, fill=1, stroke=0)
    y = H - B - 21
    T(c, v['title'], L, y, 'IS', 22, t['fg'])
    y -= 10.5
    fs = 10
    for i, (name, price) in enumerate(v['items']):
        yy = y - i * 7.0
        c.setFillColorCMYK(*[gen.C_, gen.M_, gen.Y_, K][i % 4])
        c.rect(L*mm, (yy + 0.55)*mm, 1.9*mm, 1.9*mm, fill=1, stroke=0)
        w1 = T(c, name, L + 4.2, yy, 'IT', fs, t['fg'])
        w2 = pdfmetrics.stringWidth(price, 'ITs', fs) / mm
        T(c, price, R, yy, 'ITs', fs, t['fg'], anchor='r')
        # kropki prowadzące
        x0, x1 = L + 4.2 + w1 + 1.6, R - w2 - 1.6
        c.setFillColorCMYK(*t['mute']); x = x0
        while x < x1:
            c.circle(x*mm, (yy + 0.7)*mm, 0.18*mm, fill=1, stroke=0); x += 1.25
    y = y - len(v['items']) * 7.0 - 1.5
    T(c, 'Ceny brutto (grudzień 2026). Aktualne ceny i pełna oferta: aiprints.pl', L, y, 'IT', 6.6, t['mute'])
    # kroki / atuty
    y -= 13
    T(c, v['title2'], L, y, 'IS', 20, t['fg'])
    y -= 8.5
    for i, s in enumerate(v['steps']):
        yy = y - i * 7.6
        col = [gen.C_, gen.M_, gen.Y_][i]
        c.setFillColorCMYK(*col); c.rect(L*mm, (yy - 1.3)*mm, 4.6*mm, 4.6*mm, fill=1, stroke=0)
        T(c, str(i + 1), L + 2.3, yy, 'ITb', 8, K if i == 2 else PAPER, anchor='c')
        T(c, s, L + 7.4, yy, 'IT', 9.2, t['fg'])
    # stopka: czarny pas z QR i kontaktem
    fh = 45
    c.setFillColorCMYK(*RICH); c.rect(0, 0, W*mm, (B + fh)*mm, fill=1, stroke=0)
    setcols(DARK)
    q = 26; qx, qy = R - q, B + fh - q - 6
    gen.qr(c, v['qr'], qx, qy, q, pad=2.2)
    T(c, v['qrlabel'], qx + q / 2, qy - 4, 'IT', 6.6, DARK['mute'], anchor='c')
    hh = gen.logo_box(c, L, B + fh - 6, 30, word=PAPER)
    yy = B + fh - 6 - hh - 6.5
    for k_, (s, f, z) in zip(['pin', 'tel', 'mail'], [('ul. Okrężna 98B, 41-500 Chorzów', 'IT', 8.4), ('609 040 274', 'ITs', 8.4),
                    (v['mail'], 'ITs', 8.4)]):
        gen.icon(c, k_, L, yy - 0.3, 2.6, PAPER); T(c, s, L + 4.4, yy, f, z, PAPER); yy -= 4.6
    gen.socials(c, L, B + 6.5, 3.4, fs=7.4)

def guides(c):
    c.setStrokeColorRGB(1, 0, 0); c.setLineWidth(0.3)
    c.rect(B*mm, B*mm, 148*mm, 210*mm, stroke=1, fill=0)
    c.setStrokeColorRGB(0, 0.6, 1); c.setDash(2, 2)
    c.rect((B+4)*mm, (B+4)*mm, 140*mm, 202*mm, stroke=1, fill=0); c.setDash()

def build(kind, out, show=False):
    v = V[kind]
    c = canvas.Canvas(out, pagesize=(W*mm, H*mm))
    c.setTitle(f'Ulotka A5 AiPrints – {kind}'); c.setAuthor('AiPrints.pl')
    front(c, v)
    if show: guides(c)
    c.showPage()
    back(c, v)
    if show: guides(c)
    c.showPage(); c.save()

if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2], '--guides' in sys.argv)
