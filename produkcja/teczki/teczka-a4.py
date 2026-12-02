#!/usr/bin/env python3
"""Teczka A4 AiPrints.pl wg szablonu printnet 'Szablon teczki A4 jednostronnej 5mm' (521x364 mm).
Wyjście: teczka-A4-druk.pdf (CMYK, bez linii szablonu) i teczka-A4-podglad.pdf (z liniami)."""
import re, sys, segno
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

F = '/tmp/teczka/fonts/'
def _named(f, n):
    # pliki it-*.ttf mają tę samą nazwę wewnętrzną („InterTight-Regular”) – reportlab łączy je w jeden font
    # i pogrubienia wychodzą jako zwykła czcionka (wykryte 2.12). Kopia z unikalną nazwą:
    import os
    from fontTools.ttLib import TTFont as FT
    out = F + 'rl-' + f
    if not os.path.exists(out):
        t = FT(F + f)
        for r in t['name'].names:
            if r.nameID in (1, 3, 4, 6): r.string = n
        t.save(out)
    return out
pdfmetrics.registerFont(TTFont('IT', _named('it-reg.ttf', 'InterTight-Reg')))
pdfmetrics.registerFont(TTFont('ITs', _named('it-semi.ttf', 'InterTight-SemiBold')))
pdfmetrics.registerFont(TTFont('ITb', _named('it-bold.ttf', 'InterTight-Bold')))
pdfmetrics.registerFont(TTFont('IS', F + 'is.ttf'))

W, H = 521.0, 364.0
import os
LIGHT = os.environ.get('THEME') == 'jasna'
PAPER = (0, 0, 0, 0)
BLACK = PAPER if LIGHT else (0.60, 0.40, 0.40, 1.0)      # tło: papier albo rich black
WHITE = (0, 0, 0, 1) if LIGHT else (0, 0, 0, 0)          # główny tekst
GREY = (0, 0, 0, 0.68) if LIGHT else (0.20, 0.14, 0.14, 0.38)
C_ = (1, 0, 0, 0); M_ = (0, 1, 0, 0); Y_ = (0, 0, 1, 0); K_ = (0, 0, 0, 1)

SHOP = 'https://aiprints.pl/?utm_source=teczka'
REVIEW = 'https://g.page/r/CSmfvq_Mlh6gEBM/review'

# usługi językiem klienta (kolejność jak w menu strony)
SERVICES = ['Prezenty ze zdjęciem i grawerem', 'Kryształy 3D ze zdjęciem', 'Odbitki i powiększenia zdjęć',
            'Sesje zdjęciowe, zdjęcia do dokumentów', 'Fine art i Digigraphie®', 'Kubki, koszulki, gadżety z nadrukiem',
            'Grawer i cięcie laserowe', 'Druk 3D na zamówienie', 'Plakaty, banery, roll-upy',
            'Fototapety i naklejki', 'Szyldy i oznakowanie budynków', 'Ulotki, wizytówki, druk firmowy',
            'Grafiki dla szkół i przedszkoli']

# ---------- logo (public/img/logo.svg) ----------
LOGO = open('/home/claude/aiprints-sklep/public/img/logo.svg').read()
PATHS = re.findall(r'<path d="([^"]+)"', LOGO)
CIRCLES = [tuple(map(float, m)) for m in re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)"', LOGO)]
RECTS = re.findall(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)" rx="[\d.]+" fill="(#\w+)"', LOGO)
SQCOL = {'#00b9ef': C_, '#ffda00': Y_, '#ec008c': M_, '#050505': WHITE}  # czarny kwadrat = kolor tekstu

def svgpath(c, d, p):
    """Prosty parser ścieżek SVG (komendy absolutne M L H V C S Q Z)."""
    toks = re.findall(r'[MLHVCSQZmlhvcsqz]|-?[\d.]+(?:e-?\d+)?', d)
    i = 0; cmd = None; cx = cy = 0; last_c = None; sx = sy = 0
    def num():
        nonlocal i
        v = float(toks[i]); i += 1; return v
    while i < len(toks):
        if re.match(r'[A-Za-z]', toks[i]):
            cmd = toks[i]; i += 1
            if cmd in 'Zz':
                p.close(); cx, cy = sx, sy; last_c = None; continue
        if cmd == 'M':
            cx, cy = num(), num(); p.moveTo(cx, cy); sx, sy = cx, cy; cmd = 'L'; last_c = None
        elif cmd == 'L':
            cx, cy = num(), num(); p.lineTo(cx, cy); last_c = None
        elif cmd == 'H':
            cx = num(); p.lineTo(cx, cy); last_c = None
        elif cmd == 'V':
            cy = num(); p.lineTo(cx, cy); last_c = None
        elif cmd == 'C':
            x1, y1, x2, y2, x, y = [num() for _ in range(6)]
            p.curveTo(x1, y1, x2, y2, x, y); last_c = (x2, y2); cx, cy = x, y
        elif cmd == 'S':
            x2, y2, x, y = [num() for _ in range(4)]
            x1, y1 = (2*cx - last_c[0], 2*cy - last_c[1]) if last_c else (cx, cy)
            p.curveTo(x1, y1, x2, y2, x, y); last_c = (x2, y2); cx, cy = x, y
        elif cmd == 'Q':
            qx, qy, x, y = [num() for _ in range(4)]
            p.curveTo(cx + 2/3*(qx-cx), cy + 2/3*(qy-cy), x + 2/3*(qx-x), y + 2/3*(qy-y), x, y)
            cx, cy = x, y; last_c = None
        else:
            raise ValueError(cmd)

def logo(c, x, y, w, word=WHITE, squares=True):
    """x,y = lewy dolny róg viewBox (1000x333), w = szerokość viewBox w mm."""
    s = w * mm / 1000
    c.saveState(); c.translate(x*mm, y*mm + 333*s); c.scale(s, -s)
    c.setFillColorCMYK(*word)
    p = c.beginPath()
    for d in PATHS: svgpath(c, d, p)
    for (cx, cy, r) in CIRCLES: p.circle(cx, cy, r)
    c.drawPath(p, fill=1, stroke=0, fillMode=0)  # even-odd
    if squares:
        for (rx, ry, rw, rh, col) in RECTS:
            c.setFillColorCMYK(*SQCOL[col]); c.rect(float(rx), float(ry), float(rw), float(rh), fill=1, stroke=0)
    c.restoreState()

# logo bbox w jednostkach viewBox: x 93..902.5, y 28.5..297 -> przydatne do pozycjonowania
LX0, LX1, LY0, LY1 = 93, 902.5, 28.5, 297

def logo_box(c, left, top, width, **kw):
    """Logo tak, by widoczny kształt zaczynał się w left (mm) i górą dotykał top (mm), szerokość widoczna = width mm."""
    w = width * 1000 / (LX1 - LX0)
    s = w / 1000
    x = left - LX0 * s
    y = top - (333 - LY0) * s
    logo(c, x, y, w, **kw)
    return (LY1 - LY0) * s  # wysokość widoczna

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

def qr(c, data, x, y, size, pad=2.5):
    q = segno.make(data, error='m', boost_error=False)
    n = q.symbol_size(border=0)[0]
    c.setFillColorCMYK(*PAPER)
    c.roundRect(x*mm, y*mm, size*mm, size*mm, 1.6*mm, fill=1, stroke=0)
    inner = size - 2*pad; m = inner / n
    c.setFillColorCMYK(*K_)
    for r, row in enumerate(q.matrix):
        for k, v in enumerate(row):
            if v:
                c.rect((x+pad+k*m)*mm, (y+size-pad-(r+1)*m)*mm, m*mm + 0.02, m*mm + 0.02, fill=1, stroke=0)

def text(c, s, x, y, font, size, col=WHITE, anchor='l', track=0):
    c.setFillColorCMYK(*col)
    t = c.beginText(); t.setFont(font, size); t.setCharSpace(track)
    wdt = pdfmetrics.stringWidth(s, font, size) + track * (len(s) - 1)
    xx = x*mm - (wdt if anchor == 'r' else wdt/2 if anchor == 'c' else 0)
    t.setTextOrigin(xx, y*mm); t.textOut(s); c.drawText(t)
    return wdt / mm

def stripe(c, y, x0=0, x1=W, h=2.6, gap=0.9):
    for i, col in enumerate([C_, M_, Y_]):
        c.setFillColorCMYK(*col)
        c.rect(x0*mm, (y + (2-i)*(h+gap))*mm, (x1-x0)*mm, h*mm, fill=1, stroke=0)

def trail(c, pts):
    """Piksele CMYK „wysypujące się” z logo: lista (x, y, bok) w mm, kolory po kolei C, M, Y, K/biały."""
    seq = [C_, M_, Y_, WHITE]
    for i, (x, y, s) in enumerate(pts):
        c.setFillColorCMYK(*seq[i % 4])
        c.rect((x - s/2)*mm, (y - s/2)*mm, s*mm, s*mm, fill=1, stroke=0)

def socials(c, x, y, size, label=True, fs=9):
    """Ikony Instagram, TikTok, Facebook, YouTube (jednokolorowe, kolor tekstu) + podpis. x,y = lewy dolny róg rzędu."""
    col, bg = WHITE, BLACK
    u = size / 24.0  # jednostka: ikona w kwadracie 24x24
    def P(px, py): return ((x0 + px*u)*mm, (y + (24 - py)*u)*mm)
    gap = size * 0.55
    x0 = x
    # Instagram: zaokrąglony kwadrat (kontur), koło, kropka
    c.setStrokeColorCMYK(*col); c.setFillColorCMYK(*col); c.setLineWidth(2.1*u*mm)
    c.roundRect((x0+2*u)*mm, (y+2*u)*mm, 20*u*mm, 20*u*mm, 5.5*u*mm, stroke=1, fill=0)
    c.circle((x0+12*u)*mm, (y+12*u)*mm, 4.7*u*mm, stroke=1, fill=0)
    c.circle((x0+17.6*u)*mm, (y+17.6*u)*mm, 1.35*u*mm, stroke=0, fill=1)
    # TikTok: nuta
    x0 = x + size + gap
    p = c.beginPath()
    p.moveTo(*P(13.2, 2)); p.lineTo(*P(16.6, 2))
    p.curveTo(*P(16.9, 5.2), *P(19, 7.4), *P(22, 7.6)); p.lineTo(*P(22, 11))
    p.curveTo(*P(19.9, 11), *P(18.1, 10.3), *P(16.6, 9.2)); p.lineTo(*P(16.6, 15.6))
    p.curveTo(*P(16.6, 19.6), *P(13.5, 22.4), *P(9.8, 22.4))
    p.curveTo(*P(6.1, 22.4), *P(3.2, 19.6), *P(3.2, 15.9))
    p.curveTo(*P(3.2, 12.1), *P(6.4, 9.3), *P(10.3, 9.5)); p.lineTo(*P(10.3, 13))
    p.curveTo(*P(8.2, 12.6), *P(6.6, 14.1), *P(6.6, 15.9))
    p.curveTo(*P(6.6, 17.7), *P(8.1, 19.1), *P(9.9, 19.1))
    p.curveTo(*P(11.8, 19.1), *P(13.2, 17.6), *P(13.2, 15.6)); p.close()
    c.drawPath(p, fill=1, stroke=0)
    # Facebook: koło z wyciętym „f”
    x0 = x + 2*(size + gap)
    c.setFillColorCMYK(*col); c.circle((x0+12*u)*mm, (y+12*u)*mm, 10.5*u*mm, stroke=0, fill=1)
    p = c.beginPath()
    p.moveTo(*P(13.4, 22.6)); p.lineTo(*P(13.4, 14.2)); p.lineTo(*P(16.2, 14.2)); p.lineTo(*P(16.6, 11)); p.lineTo(*P(13.4, 11))
    p.lineTo(*P(13.4, 9)); p.curveTo(*P(13.4, 8), *P(13.8, 7.4), *P(15.1, 7.4)); p.lineTo(*P(16.7, 7.4)); p.lineTo(*P(16.7, 4.6))
    p.curveTo(*P(16.2, 4.5), *P(15.2, 4.4), *P(14.3, 4.4)); p.curveTo(*P(11.6, 4.4), *P(10, 6), *P(10, 8.8))
    p.lineTo(*P(10, 11)); p.lineTo(*P(7.4, 11)); p.lineTo(*P(7.4, 14.2)); p.lineTo(*P(10, 14.2)); p.lineTo(*P(10, 22.6)); p.close()
    c.setFillColorCMYK(*bg); c.drawPath(p, fill=1, stroke=0)
    # YouTube: zaokrąglony prostokąt z wyciętym trójkątem
    x0 = x + 3*(size + gap)
    c.setFillColorCMYK(*col); c.roundRect((x0+0.5*u)*mm, (y+4.5*u)*mm, 23*u*mm, 15*u*mm, 4.2*u*mm, stroke=0, fill=1)
    p = c.beginPath(); p.moveTo(*P(9.6, 7.9)); p.lineTo(*P(16.2, 12)); p.lineTo(*P(9.6, 16.1)); p.close()
    c.setFillColorCMYK(*bg); c.drawPath(p, fill=1, stroke=0)
    if label:
        tx = x + 4*size + 3*gap + size*0.7
        text(c, '@aiprints.pl', tx, y + size*0.28, 'ITs', fs, WHITE)
        return tx

def motif(c, x, y, size, alpha=1.0):
    """Duże kwadraty z logo jako delikatny motyw tła. x,y = lewy dolny róg układu, size = bok kwadratu (mm)."""
    if not LIGHT: return
    t = TINT
    cols = {'#00b9ef': (0.16, 0.01, 0.01, t[3]), '#ffda00': (0.02, 0.01, 0.20, t[3]),
            '#ec008c': (0.02, 0.15, 0.01, t[3]), '#050505': (0.02, 0.01, 0.01, 0.16)}
    k = size / 34.5
    for (rx, ry, rw, rh, col) in RECTS:
        rx, ry, rw, rh = map(float, (rx, ry, rw, rh))
        c.setFillColorCMYK(*cols[col])
        c.rect((x + (rx - 280) * k) * mm, (y + (126.5 - ry - rh) * k) * mm, rw * k * mm, rh * k * mm, fill=1, stroke=0)

# ---------- szablon (podgląd) ----------
def template_lines(c, src='/mnt/user-data/uploads/AiPrints_Reklamy/Printnet/Szablon teczki A4 jednostronnej 5mm.pdf'):
    import fitz
    d = fitz.open(src)
    p = d[0]; Hp = p.rect.height
    cols = {(1.0, 0.0, 0.0): (0.84, 0.16, 0.16), (1.0, 1.0, 0.0): (1, 0.9, 0), (0.0, 0.59, 0.25): (0.1, 0.8, 0.4), (0.0, 0.62, 0.89): (0.2, 0.7, 1), (0.93, 0.11, 0.14): (0.84, 0.16, 0.16), (1.0, 0.95, 0.0): (1, 0.9, 0), (0.0, 0.65, 0.32): (0.1, 0.8, 0.4), (0.0, 0.68, 0.94): (0.2, 0.7, 1)}
    for dr in p.get_drawings():
        col = dr.get('color')
        if not col: continue
        key = tuple(round(v, 2) for v in col)
        if key not in cols: continue
        c.setStrokeColorRGB(*cols[key]); c.setLineWidth(0.6)
        if dr.get('dashes') and dr['dashes'] != '[] 0': c.setDash(3, 2)
        else: c.setDash()
        pp = c.beginPath(); first = True
        for it in dr['items']:
            pts = [x for x in it[1:] if hasattr(x, 'x')]
            a = pts[0]
            if first: pp.moveTo(a.x, Hp - a.y); first = False
            if it[0] == 'l': pp.lineTo(pts[1].x, Hp - pts[1].y)
            elif it[0] == 'c': pp.curveTo(pts[1].x, Hp-pts[1].y, pts[2].x, Hp-pts[2].y, pts[3].x, Hp-pts[3].y)
        c.drawPath(pp, stroke=1, fill=0)
    c.setDash()

def build(out, preview=False):
    c = canvas.Canvas(out, pagesize=(W*mm, H*mm))
    c.setTitle('Teczka A4 AiPrints.pl'); c.setAuthor('AiPrints.pl')
    c.setFillColorCMYK(*BLACK); c.rect(0, 0, W*mm, H*mm, fill=1, stroke=0)

    trail(c, [(372, 300, 3.2), (382, 306, 4), (391, 300, 3), (398, 312, 5), (410, 306, 4), (418, 320, 6.5),
              (432, 312, 5), (441, 328, 8), (456, 320, 6), (466, 336, 10), (484, 328, 8), (494, 345, 13), (512, 338, 11), (510, 356, 15)])
    trail(c, [(140, 333, 2.4), (147, 337, 3), (153, 332, 2.4), (160, 340, 3.6)])
    # pasek CMYK przez tył, grzbiet i przód (ta sama wysokość)
    stripe(c, 70, 79.2, 517.3)

    # ===== PRZÓD (strona 1): x 299.4–514.3, y 50.6–353.6 =====
    FX = 299.4 + 22
    logo_box(c, FX, 318, 150)
    text(c, 'Twoje zdjęcie, imię, logo —', FX, 236, 'IS', 30)
    text(c, 'w krysztale, na drewnie,', FX, 224, 'IS', 30, GREY)
    text(c, 'na papierze, na ścianie.', FX, 212, 'IS', 30, GREY)
    text(c, 'PREZENTY PERSONALIZOWANE · DRUK · GRAWER · FINE ART', FX, 96, 'ITs', 8.6, WHITE, track=1.1)
    text(c, 'Pracownia w Chorzowie', FX, 60, 'IT', 9.5, GREY)
    text(c, 'aiprints.pl', 514.3 - 22, 60, 'ITs', 9.5, WHITE, anchor='r')

    # ===== TYŁ (strona 4): x 79.2–294.2, y 50.7–353.6 =====
    BX = 79.2 + 22
    logo_box(c, BX, 330, 62)
    text(c, 'Pracownia personalizacji i druku w Chorzowie.', BX, 296, 'IS', 17, GREY)
    # opinia + QR
    qs = 32
    qr(c, REVIEW, BX, 160, qs)
    tx = BX + qs + 8
    text(c, 'Zadowolony z zamówienia?', tx, 184, 'IS', 21)
    text(c, 'Zeskanuj kod i zostaw opinię w Google.', tx, 175, 'IT', 9.5, GREY)
    text(c, 'Każda opinia pomaga małej pracowni.', tx, 169.5, 'IT', 9.5, GREY)
    text(c, '★★★★★', tx, 162, 'IT', 11, M_ if LIGHT else Y_, track=1.5)
    # kontakt
    y0 = 132; lh = 6.4
    text(c, 'AiPrints.pl', BX, y0, 'ITs', 10.5)
    for i, (k_, t_, f_) in enumerate([('pin', 'ul. Okrężna 98B, 41-500 Chorzów', 'IT'), ('tel', '609 040 274', 'ITs'),
                                       ('mail', 'kontakt@aiprints.pl', 'IT'), ('www', 'aiprints.pl', 'ITs')]):
        icon(c, k_, BX, y0 - (i + 1)*lh - 0.35, 3.0, WHITE)
        text(c, t_, BX + 5.2, y0 - (i + 1)*lh, f_, 10, WHITE if f_ == 'ITs' else GREY)
    text(c, 'Obserwuj nas', BX, 93.5, 'IT', 9, GREY)
    socials(c, BX + 24, 91.6, 5.2, fs=10)

    # ===== SKRZYDEŁKO BOCZNE: x 6.3–74.5 (widoczne nad y≈96), wizytówka 15.9–65.9 x 149.8–239.8 =====
    WX = 15.9
    logo_box(c, WX, 332, 46)
    yy = 310
    for s_ in SERVICES:
        text(c, s_, WX, yy, 'IT', 7.9, GREY); yy -= 4.75
    text(c, 'miejsce na wizytówkę', 40.9, 194, 'IT', 7.5, (0, 0, 0, 0.35) if LIGHT else (0.3, 0.22, 0.22, 0.6), anchor='c')
    text(c, 'Masz pytanie?', WX, 136, 'IS', 15)
    icon(c, 'tel', WX, 126.6, 3.0, WHITE); text(c, '609 040 274', WX + 5, 127, 'ITs', 10)
    icon(c, 'mail', WX, 120.7, 2.7, WHITE); text(c, 'kontakt@aiprints.pl', WX + 5, 121, 'IT', 8.6, GREY)

    # ===== KIESZEŃ (obrót 180°): x 81.3–292.7, y 7.5–46; widoczne x≈150–268 =====
    c.saveState()
    cx, cy = (150 + 268) / 2, (7.5 + 46) / 2
    c.translate(cx*mm, cy*mm); c.rotate(180); c.translate(-cx*mm, -cy*mm)
    # po obrocie układ czyta się normalnie w prostokącie x 150–268, y 7.5–46
    # strefa bezpieczna szablonu po obrocie: y 7.5–29.5 (przy zgięciu), x 150–268
    PL = 153; qs2 = 17
    qr(c, SHOP, 265 - qs2, 10, qs2, pad=1.6)
    text(c, 'Dziękujemy za zamówienie!', PL, 20, 'IS', 21)
    text(c, 'Zamów ponownie lub zobacz nowości:', PL, 13.2, 'IT', 8.4, GREY)
    text(c, 'aiprints.pl', PL + pdfmetrics.stringWidth('Zamów ponownie lub zobacz nowości: ', 'IT', 8.4)/mm, 13.2, 'ITs', 8.4)
    c.restoreState()

    if preview: template_lines(c)
    c.showPage(); c.save()

if __name__ == '__main__':
  sfx = '-jasna' if LIGHT else ''
  build(f'/tmp/teczka/teczka-A4{sfx}-raw.pdf')
  build(f'/tmp/teczka/teczka-A4{sfx}-podglad-raw.pdf', preview=True)
  print('ok')
