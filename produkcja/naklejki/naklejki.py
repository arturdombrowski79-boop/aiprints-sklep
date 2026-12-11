#!/usr/bin/env python3
"""Arkusz naklejek na paczki AiPrints.pl – 300×400 mm do druku UV (stołowa drukarka) i cięcia po konturze.

Uruchom:  python3 naklejki.py <katalog_wyjściowy>
Wyjście:
  naklejki-arkusz-30x40-druk+ciecie.pdf  – grafika CMYK + linie cięcia w kolorze dodatkowym „CutContour” (overprint)
  naklejki-arkusz-30x40-druk.pdf         – sama grafika (bez linii cięcia)
  naklejki-arkusz-30x40-ciecie.pdf/.svg  – same linie cięcia (ploter / inny program)
  naklejki-podglad.png                   – podgląd z liniami cięcia
Wersja do lasera xTool (druk UV, potem kiss-cut laserem):  python3 naklejki.py <katalog> --laser
  naklejki-laser-30x40-DRUK-UV.pdf       – grafika + 4 krzyżyki wyrównania w narożnikach
  naklejki-laser-30x40-CIECIE-xtool.svg  – czerwone = cięcie, niebieskie krzyżyki = tylko do wyrównania (nie ciąć)
Wersja z OPOS (druk UV, potem cięcie 1:1 na Summa S3 bez Caldery):  python3 naklejki.py <katalog> --opos
  naklejki-opos-30x40-DRUK-UV.pdf        – grafika + znaczniki OPOS (bez linii cięcia)
  naklejki-opos-30x40-CIECIE-summa.pdf/.svg – linie CutContour + te same znaczniki w tym samym miejscu
Cały tekst jest zamieniony na krzywe (kształty liter z fontów, uharfbuzz + fontTools), spad 2 mm.
Fonty: Inter Tight (wagi 400/600/800 z fontu zmiennego) i Instrument Serif Italic z google/fonts –
pobierane do $FONTS (domyślnie /tmp/nkl/fonts), jeśli ich nie ma.
"""
import os, re, sys, pathlib, subprocess, urllib.request
import segno, uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import CMYKColorSep

R = pathlib.Path(__file__).resolve().parents[2]
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
LASER = '--laser' in sys.argv  # wersja do cięcia laserem xTool (kiss-cut) – krzyżyki do wyrównania zamiast OPOS
OPOS = '--opos' in sys.argv    # wersja do cięcia 1:1 na Summa S3 z czytaniem znaczników OPOS (bez Caldery)
OUT = pathlib.Path(ARGS[0] if ARGS else '.')
OUT.mkdir(parents=True, exist_ok=True)

W, H = 300.0, 400.0     # arkusz
MARGIN = 10.0           # od krawędzi arkusza do linii cięcia (w wersji OPOS większy – patrz niżej)
# Summa OPOS: kwadrat 3 mm (= „mark size” w ploterze), 5 mm od grafiki, ≥10 mm od krawędzi materiału
# (tu 12 mm – miejsce na rolki dociskowe), rzędy znaczników co ≤300 mm wzdłuż dłuższego boku.
OPOS_SIZE, OPOS_GAP, OPOS_EDGE, OPOS_STEP = 3.0, 5.0, 12.0, 300.0
if OPOS: MARGIN = OPOS_EDGE + OPOS_SIZE + OPOS_GAP + 2.0   # 22 mm do linii cięcia (spad 2 mm mieści się przed odstępem 5 mm)
BLEED = 2.0             # spad poza linię cięcia
GAP = 5.0               # odstęp między liniami cięcia sąsiednich naklejek

SHOP = 'https://aiprints.pl/?utm_source=naklejka&utm_medium=paczka'
REVIEW = 'https://g.page/r/CSmfvq_Mlh6gEBM/review'

# ---------- kolory (CMYK 0–1) ----------
WHITE = (0, 0, 0, 0); K = (0, 0, 0, 1); RICH = (0.60, 0.40, 0.40, 1.0)
C_ = (1, 0, 0, 0); M_ = (0, 1, 0, 0); Y_ = (0, 0, 1, 0)
GREY = (0, 0, 0, 0.62); LGREY = (0, 0, 0, 0.35); GOLD = (0, 0.28, 1, 0)
CUT = CMYKColorSep(0, 1, 0, 0, spotName='CutContour', density=1)

# ---------- fonty -> krzywe ----------
FD = pathlib.Path(os.environ.get('FONTS', '/tmp/nkl/fonts'))
def fonts():
    FD.mkdir(parents=True, exist_ok=True)
    base = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'
    if not (FD / 'it.ttf').exists():
        urllib.request.urlretrieve(base + 'intertight/InterTight%5Bwght%5D.ttf', FD / 'it.ttf')
    if not (FD / 'isi.ttf').exists():
        urllib.request.urlretrieve(base + 'instrumentserif/InstrumentSerif-Italic.ttf', FD / 'isi.ttf')
    from fontTools.varLib.instancer import instantiateVariableFont
    for w in (400, 600, 800):
        if not (FD / f'it{w}.ttf').exists():
            f = TTFont(FD / 'it.ttf'); instantiateVariableFont(f, {'wght': w}, inplace=True); f.save(FD / f'it{w}.ttf')
fonts()

class Font:
    def __init__(self, path):
        data = open(path, 'rb').read()
        self.hb = hb.Font(hb.Face(data)); self.tt = TTFont(path)
        self.upm = self.tt['head'].unitsPerEm; self.gs = self.tt.getGlyphSet(); self.order = self.tt.getGlyphOrder()
    def shape(self, s):
        b = hb.Buffer(); b.add_str(s); b.guess_segment_properties(); hb.shape(self.hb, b, {'kern': True, 'liga': True})
        return b.glyph_infos, b.glyph_positions
    def width(self, s, size, track=0):
        _, pos = self.shape(s)
        return sum(p.x_advance for p in pos) / self.upm * size + track * (len(pos) - 1)

FONT = {'r': Font(FD / 'it400.ttf'), 's': Font(FD / 'it600.ttf'), 'b': Font(FD / 'it800.ttf'), 'i': Font(FD / 'isi.ttf')}

class RLPen(BasePen):
    def __init__(self, gs, path, x, y, k):
        super().__init__(gs); self.p, self.x, self.y, self.k = path, x, y, k
    def T(self, pt): return (self.x + pt[0] * self.k, self.y + pt[1] * self.k)
    def _moveTo(self, pt): self.p.moveTo(*self.T(pt))
    def _lineTo(self, pt): self.p.lineTo(*self.T(pt))
    def _curveToOne(self, a, b, c): self.p.curveTo(*self.T(a), *self.T(b), *self.T(c))
    def _closePath(self): self.p.close()

def text(c, s, x, y, f='r', size=3.0, col=K, anchor='l', track=0.0):
    """Tekst jako krzywe. x, y w mm (linia bazowa), size = wysokość kegla w mm, track w mm."""
    F = FONT[f]; wdt = F.width(s, size, track)
    x0 = x - (wdt if anchor == 'r' else wdt / 2 if anchor == 'c' else 0)
    k = size / F.upm * mm
    infos, pos = F.shape(s)
    p = c.beginPath(); cx = x0 * mm
    for inf, ps in zip(infos, pos):
        g = F.gs[F.order[inf.codepoint]]
        g.draw(RLPen(F.gs, p, cx + ps.x_offset * k, y * mm + ps.y_offset * k, k))
        cx += ps.x_advance * k + track * mm
    c.setFillColorCMYK(*col); c.drawPath(p, fill=1, stroke=0, fillMode=1)  # nonzero
    return wdt

def fit(s, f, size, maxw, track=0.0):
    while FONT[f].width(s, size, track) > maxw and size > 1: size -= 0.05
    return size

# ---------- logo z public/img/logo.svg ----------
LOGO = (R / 'public/img/logo.svg').read_text()
PATHS = re.findall(r'<path d="([^"]+)"', LOGO)
CIRCLES = [tuple(map(float, m)) for m in re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)"', LOGO)]
RECTS = re.findall(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)" rx="[\d.]+" fill="(#\w+)"', LOGO)
LX0, LX1, LY0, LY1 = 93, 902.5, 28.5, 297   # obrys logo w jednostkach viewBox

def svgpath(d, p):
    toks = re.findall(r'[MLHVCSQZmlhvcsqz]|-?[\d.]+(?:e-?\d+)?', d)
    i = 0; cmd = None; cx = cy = sx = sy = 0; lc = None
    def num():
        nonlocal i
        v = float(toks[i]); i += 1; return v
    while i < len(toks):
        if re.match(r'[A-Za-z]', toks[i]):
            cmd = toks[i]; i += 1
            if cmd in 'Zz': p.close(); cx, cy = sx, sy; continue
        if cmd == 'M': cx, cy = num(), num(); p.moveTo(cx, cy); sx, sy = cx, cy; cmd = 'L'; lc = None
        elif cmd == 'L': cx, cy = num(), num(); p.lineTo(cx, cy); lc = None
        elif cmd == 'H': cx = num(); p.lineTo(cx, cy); lc = None
        elif cmd == 'V': cy = num(); p.lineTo(cx, cy); lc = None
        elif cmd == 'C':
            a = [num() for _ in range(6)]; p.curveTo(*a); cx, cy = a[4], a[5]; lc = (a[2], a[3])
        elif cmd == 'S':
            x2, y2, x, y = [num() for _ in range(4)]
            x1, y1 = (2*cx - lc[0], 2*cy - lc[1]) if lc else (cx, cy)
            p.curveTo(x1, y1, x2, y2, x, y); lc = (x2, y2); cx, cy = x, y
        elif cmd == 'Q':
            lc = None; qx, qy, x, y = [num() for _ in range(4)]
            p.curveTo(cx + 2/3*(qx-cx), cy + 2/3*(qy-cy), x + 2/3*(qx-x), y + 2/3*(qy-y), x, y); cx, cy = x, y
        else: raise ValueError(cmd)

def logo(c, x, y, w, word=K, black_sq=None):
    """Logo o szerokości w mm (obrys liter), x,y = lewy dolny róg obrysu. Zwraca wysokość w mm."""
    s = w / (LX1 - LX0) * mm
    hgt = (LY1 - LY0) * s / mm
    c.saveState(); c.translate(x * mm - LX0 * s, y * mm + LY1 * s); c.scale(s, -s)
    c.setFillColorCMYK(*word); p = c.beginPath()
    for d in PATHS: svgpath(d, p)
    for (cx, cy, r) in CIRCLES: p.circle(cx, cy, r)
    c.drawPath(p, fill=1, stroke=0, fillMode=0)
    col = {'#00b9ef': C_, '#ffda00': Y_, '#ec008c': M_, '#050505': black_sq or word}
    for (rx, ry, rw, rh, cl) in RECTS:
        c.setFillColorCMYK(*col[cl]); c.rect(float(rx), float(ry), float(rw), float(rh), fill=1, stroke=0)
    c.restoreState()
    return hgt

def squares(c, x, y, s, cols=(C_, M_, Y_), gap=None):
    gap = s * 0.25 if gap is None else gap
    for i, col in enumerate(cols):
        c.setFillColorCMYK(*col); c.rect((x + i * (s + gap)) * mm, y * mm, s * mm, s * mm, fill=1, stroke=0)

def qr(c, data, x, y, size, col=K):
    q = segno.make(data, error='m', boost_error=False)
    n = q.symbol_size(border=0)[0]; m = size / n
    c.setFillColorCMYK(*col); p = c.beginPath()
    for r, row in enumerate(q.matrix):
        for k, v in enumerate(row):
            if v: p.rect((x + k*m) * mm, (y + size - (r+1)*m) * mm, m * mm + 0.03, m * mm + 0.03)
    c.drawPath(p, fill=1, stroke=0)

def star(c, cx, cy, r, col=GOLD):
    import math
    p = c.beginPath()
    for i in range(10):
        a = math.pi/2 + i * math.pi/5; rr = r if i % 2 == 0 else r * 0.45
        (p.moveTo if i == 0 else p.lineTo)((cx + rr*math.cos(a)) * mm, (cy + rr*math.sin(a)) * mm)
    p.close(); c.setFillColorCMYK(*col); c.drawPath(p, fill=1, stroke=0)

def heart(c, cx, cy, s, col=M_):
    p = c.beginPath(); P = lambda u, v: ((cx + u*s) * mm, (cy + v*s) * mm)
    p.moveTo(*P(0, -0.5)); p.curveTo(*P(-0.15, -0.35), *P(-0.5, -0.1), *P(-0.5, 0.15))
    p.curveTo(*P(-0.5, 0.42), *P(-0.2, 0.55), *P(0, 0.3)); p.curveTo(*P(0.2, 0.55), *P(0.5, 0.42), *P(0.5, 0.15))
    p.curveTo(*P(0.5, -0.1), *P(0.15, -0.35), *P(0, -0.5)); p.close()
    c.setFillColorCMYK(*col); c.drawPath(p, fill=1, stroke=0)

def glass(c, x, y, h, col=K):
    """Ikona kieliszka (delikatne) – x,y lewy dolny róg, wysokość h mm."""
    u = h / 24; P = lambda a, b: ((x + a*u) * mm, (y + b*u) * mm)
    c.setStrokeColorCMYK(*col); c.setLineWidth(1.8*u*mm); c.setLineCap(1); c.setLineJoin(1)
    p = c.beginPath(); p.moveTo(*P(5, 23)); p.lineTo(*P(19, 23)); p.curveTo(*P(19.5, 16), *P(17, 11.5), *P(12, 11))
    p.curveTo(*P(7, 11.5), *P(4.5, 16), *P(5, 23)); p.close(); c.drawPath(p, stroke=1, fill=0)
    c.line(*P(12, 11), *P(12, 2)); c.line(*P(7, 1.5), *P(17, 1.5))
    c.setFillColorCMYK(*col); p = c.beginPath(); p.moveTo(*P(5.4, 19)); p.lineTo(*P(18.6, 19))
    p.curveTo(*P(18.4, 15), *P(16, 12.4), *P(12, 12.2)); p.curveTo(*P(8, 12.4), *P(5.6, 15), *P(5.4, 19)); p.close()
    c.drawPath(p, fill=1, stroke=0)

# ---------- kształty: tło ze spadem + linia cięcia ----------
def bg_rr(c, x, y, w, h, r, col):
    c.setFillColorCMYK(*col); b = BLEED
    c.roundRect((x-b)*mm, (y-b)*mm, (w+2*b)*mm, (h+2*b)*mm, (r+b)*mm, fill=1, stroke=0)
def bg_circle(c, cx, cy, r, col):
    c.setFillColorCMYK(*col); c.circle(cx*mm, cy*mm, (r + BLEED)*mm, fill=1, stroke=0)

# ---------- wzory (x, y = lewy dolny róg linii cięcia) ----------
def adres(c, x, y, w=95, h=45):
    bg_rr(c, x, y, w, h, 3, WHITE)
    # pasek CMY u góry (wchodzi w spad)
    for i, col in enumerate((C_, M_, Y_)):
        c.setFillColorCMYK(*col); c.rect((x - BLEED + i*(w + 2*BLEED)/3)*mm, (y + h - 2.2)*mm, (w + 2*BLEED)/3*mm + 0.2, (2.2 + BLEED)*mm, fill=1, stroke=0)
    lw = 36; lh = (LY1 - LY0) / (LX1 - LX0) * lw
    logo(c, x + 5, y + (h - 2.2 - lh) / 2 - 1.5, lw)
    text(c, 'pracownia druku i personalizacji', x + 5 + lw/2, y + 6.2, 'r', 2.15, GREY, 'c')
    c.setFillColorCMYK(*LGREY); c.rect((x + 46)*mm, (y + 6)*mm, 0.25*mm, (h - 15)*mm, fill=1, stroke=0)
    tx = x + 50; ty = y + h - 10
    text(c, 'NADAWCA', tx, ty, 's', 2.4, M_, track=0.35)
    lines = [('AiPrints.pl', 'b', 4.0, K), ('ul. Okrężna 98B', 'r', 3.3, K), ('41-500 Chorzów', 'r', 3.3, K),
             ('tel. 609 040 274', 's', 3.3, K), ('aiprints.pl', 's', 3.3, M_)]
    ty -= 5.6
    for s, f, sz, col in lines:
        text(c, s, tx, ty, f, sz, col); ty -= 5.0 if f != 'b' else 5.4
    return ('rr', x, y, w, h, 3)

def opinia(c, x, y, s=62):
    bg_rr(c, x, y, s, s, 4, WHITE)
    cx = x + s/2
    text(c, 'Dziękujemy!', cx, y + s - 9.2, 'b', fit('Dziękujemy!', 'b', 7.2, s - 10), K, 'c')
    text(c, 'Zostaw nam opinię w Google', cx, y + s - 14.2, 'r', 2.9, GREY, 'c')
    q = 28; qr(c, REVIEW, cx - q/2, y + 12.5, q)
    for i in range(5): star(c, cx - 10 + i*5, y + 8.6, 1.9)
    text(c, 'zeskanuj aparatem · aiprints.pl', cx, y + 3.6, 'r', 2.3, LGREY, 'c')
    return ('rr', x, y, s, s, 4)

def dziekujemy(c, x, y, d=62):
    r = d/2; cx, cy = x + r, y + r
    bg_circle(c, cx, cy, r, M_)
    text(c, 'Dziękujemy', cx, cy + 3.2, 'i', fit('Dziękujemy', 'i', 13.5, d - 12), WHITE, 'c')
    text(c, 'ZA ZAKUP!', cx, cy - 4.6, 'b', 4.6, WHITE, 'c', track=0.5)
    sq = 2.6; squares(c, cx - (3*sq + 2*0.65)/2, cy + 13.2, sq, (C_, Y_, WHITE), 0.65)
    text(c, 'aiprints.pl', cx, cy - 15.5, 's', 3.4, WHITE, 'c')
    return ('circle', cx, cy, r)

def reklama(c, x, y, w=135, h=40):
    bg_rr(c, x, y, w, h, 3, RICH)
    lw = 40; lh = (LY1 - LY0) / (LX1 - LX0) * lw
    logo(c, x + 6, y + h/2 - lh/2 + 1, lw, word=WHITE)
    q = 27; qx = x + w - q - 6; qy = y + (h - q)/2
    c.setFillColorCMYK(*WHITE); c.roundRect((qx - 1.6)*mm, (qy - 1.6)*mm, (q + 3.2)*mm, (q + 3.2)*mm, 1.6*mm, fill=1, stroke=0)
    qr(c, SHOP, qx, qy, q)
    tx = x + 52; tw = qx - 4 - tx
    text(c, 'Prezenty ze zdjęciem', tx, y + h - 11.5, 'b', fit('Prezenty ze zdjęciem', 'b', 4.6, tw), WHITE)
    text(c, 'i Twoim imieniem', tx, y + h - 17, 'b', fit('Prezenty ze zdjęciem', 'b', 4.6, tw), WHITE)
    text(c, 'grawer · druk UV · fine art · druk 3D', tx, y + h - 23.5, 'r', fit('grawer · druk UV · fine art · druk 3D', 'r', 2.7, tw), (0, 0, 0, 0.25))
    text(c, 'aiprints.pl', tx, y + 6.5, 'b', 4.4, M_)
    squares(c, tx + FONT['b'].width('aiprints.pl', 4.4) + 2, y + 6.7, 2.2, (C_, M_, Y_), 0.6)
    return ('rr', x, y, w, h, 3)

def plomba(c, x, y, w=135, h=22):
    bg_rr(c, x, y, w, h, 2.5, WHITE)
    for i, col in enumerate((C_, M_, Y_)):    # pionowe paski CMY po prawej, w spad
        c.setFillColorCMYK(*col); c.rect((x + w - 9 + i*3)*mm, (y - BLEED)*mm, 3*mm + 0.2, (h + 2*BLEED)*mm, fill=1, stroke=0)
    lw = 30; lh = (LY1 - LY0) / (LX1 - LX0) * lw
    logo(c, x + 5, y + h/2 - lh/2, lw)
    c.setFillColorCMYK(*LGREY); c.rect((x + 39)*mm, (y + 4.5)*mm, 0.25*mm, (h - 9)*mm, fill=1, stroke=0)
    tx = x + 43
    wd = text(c, 'Zapakowane z sercem', tx, y + 12.2, 'b', 4.4, K)
    heart(c, tx + wd + 3.2, y + 13.7, 3.6)
    text(c, 'w naszej pracowni w Chorzowie · aiprints.pl', tx, y + 6.3, 'r', 2.75, GREY)
    return ('rr', x, y, w, h, 2.5)

def mala(c, x, y, d=30, col=M_):
    r = d/2; cx, cy = x + r, y + r
    bg_circle(c, cx, cy, r, col)
    fg = K if col == Y_ else WHITE
    text(c, 'Dzięki!', cx, cy - 0.4, 'i', fit('Dzięki!', 'i', 9.5, d - 8), fg, 'c')
    text(c, 'aiprints.pl', cx, cy - 7.4, 's', 2.5, fg, 'c')
    sq = 1.6; cols = [cl for cl in (C_, M_, Y_, K) if cl != col][:3]
    if col == K: cols = (C_, M_, Y_)
    squares(c, cx - (3*sq + 2*0.45)/2, cy + 6.4, sq, cols, 0.45)
    return ('circle', cx, cy, r)

def ostroznie(c, x, y, w=88, h=34):
    bg_rr(c, x, y, w, h, 3, Y_)
    glass(c, x + 6, y + 7, 20)
    tx = x + 27
    text(c, 'OSTROŻNIE', tx, y + h - 13, 'b', fit('OSTROŻNIE', 'b', 7.4, w - 32), K)
    text(c, 'Delikatna zawartość', tx, y + h - 19.5, 's', 3.4, K)
    text(c, 'szkło · kryształ · akryl', tx, y + h - 24.4, 'r', 3.0, K)
    text(c, 'aiprints.pl', x + w - 4, y + 3.6, 's', 2.4, K, 'r')
    return ('rr', x, y, w, h, 3)

# ---------- układ arkusza ----------
CYC = (C_, M_, Y_, K)
ROWS = [
    (45, [('adres', 95), ('adres', 95), ('mala', 30, M_), ('mala', 30, C_)]),
    (62, [('opinia', 62), ('dziekujemy', 62), ('opinia', 62), ('dziekujemy', 62)]),
    (40, [('reklama', 135), ('reklama', 135)]),
    (22, [('plomba', 135), ('plomba', 135)]),
    (45, [('adres', 95), ('adres', 95), ('mala', 30, Y_), ('mala', 30, K)]),
    (62, [('dziekujemy', 62), ('opinia', 62), ('dziekujemy', 62), ('opinia', 62)]),
    (34, [('ostroznie', 88), ('ostroznie', 88), ('ostroznie', 88)]),
    (30, [('mala', 30, C) for C in CYC * 2]),
]
if OPOS:   # pole naklejek 256×356 mm
    ROWS = [
        (45, [('adres', 95), ('adres', 95), ('mala', 30, M_)]),
        (60, [('opinia', 60), ('dziekujemy', 60), ('opinia', 60), ('dziekujemy', 60)]),
        (40, [('reklama', 125), ('reklama', 125)]),
        (22, [('plomba', 125), ('plomba', 125)]),
        (45, [('adres', 95), ('adres', 95), ('mala', 30, C_)]),
        (60, [('dziekujemy', 60), ('opinia', 60), ('dziekujemy', 60), ('opinia', 60)]),
        (34, [('ostroznie', 82), ('ostroznie', 82), ('ostroznie', 82)]),
    ]
FN = {'adres': adres, 'opinia': opinia, 'dziekujemy': dziekujemy, 'reklama': reklama, 'plomba': plomba,
      'mala': mala, 'ostroznie': ostroznie}

def layout():
    total_h = sum(h for h, _ in ROWS) + GAP * (len(ROWS) - 1)
    assert total_h <= H - 2*MARGIN, total_h
    vgap = (H - 2*MARGIN - sum(h for h, _ in ROWS)) / (len(ROWS) - 1)
    y = H - MARGIN; items = []
    for h, row in ROWS:
        y -= h
        rw = sum(it[1] for it in row) + GAP * (len(row) - 1)
        assert rw <= W - 2*MARGIN, (row, rw)
        hgap = (W - 2*MARGIN - sum(it[1] for it in row)) / (len(row) - 1) if len(row) > 1 else 0
        hgap = min(hgap, 10); x = (W - (sum(it[1] for it in row) + hgap*(len(row)-1))) / 2
        for it in row:
            items.append((it, x, y + (h - (it[1] if it[0] in ('mala', 'dziekujemy', 'opinia') else h)) / 2)); x += it[1] + hgap
        y -= vgap
    return items

def draw_cut(c, shape):
    c.setStrokeColor(CUT); c.setStrokeOverprint(True); c.setLineWidth(0.25)
    if shape[0] == 'rr':
        _, x, y, w, h, r = shape; c.roundRect(x*mm, y*mm, w*mm, h*mm, r*mm, fill=0, stroke=1)
    else:
        _, cx, cy, r = shape; c.circle(cx*mm, cy*mm, r*mm, fill=0, stroke=1)

def opos_marks():
    """Znaczniki OPOS: lewy dolny róg każdego kwadratu (mm). Narożniki + rzędy pośrednie wzdłuż dłuższego boku."""
    import math
    e = OPOS_EDGE; x0, x1 = e, W - e - OPOS_SIZE; y0, y1 = e, H - e - OPOS_SIZE
    n = max(1, math.ceil((y1 - y0) / OPOS_STEP))
    return [(x, y0 + (y1 - y0) * i / n) for i in range(n + 1) for x in (x0, x1)]

def draw_opos(c):
    c.setFillColorCMYK(0, 0, 0, 1)   # czysta czerń K100 – czujnik OPOS
    for x, y in opos_marks(): c.rect(x*mm, y*mm, OPOS_SIZE*mm, OPOS_SIZE*mm, fill=1, stroke=0)

CROSS = 8.0   # krzyżyk wyrównania: ramię 8 mm, środek 5 mm od krawędzi arkusza
def crosses():
    return [(5.0, 5.0), (W - 5.0, 5.0), (5.0, H - 5.0), (W - 5.0, H - 5.0)]
def draw_crosses(c):
    c.setStrokeColorCMYK(0, 0, 0, 1); c.setLineWidth(0.25 * mm)
    for x, y in crosses():
        c.line((x - CROSS/2)*mm, y*mm, (x + CROSS/2)*mm, y*mm); c.line(x*mm, (y - CROSS/2)*mm, x*mm, (y + CROSS/2)*mm)

def build(path, art=True, cut=True, marks=False):
    c = canvas.Canvas(str(path), pagesize=(W*mm, H*mm))
    c.setTitle('AiPrints.pl – naklejki na paczki 30×40 cm'); c.setAuthor('AiPrints.pl')
    shapes = []
    for it, x, y in layout():
        if art:
            st = FN[it[0]](c, x, y, it[1], *it[2:]) if it[0] != 'mala' else mala(c, x, y, it[1], it[2])
        else:
            st = (('circle', x + it[1]/2, y + it[1]/2, it[1]/2) if it[0] in ('mala', 'dziekujemy')
                  else ('rr', x, y, it[1], {'adres': 45, 'opinia': it[1], 'reklama': 40, 'plomba': 22, 'ostroznie': 34}[it[0]],
                        {'plomba': 2.5, 'opinia': 4}.get(it[0], 3)))
        shapes.append(st)
    if marks: draw_opos(c) if OPOS else draw_crosses(c)
    if cut:
        for st in shapes: draw_cut(c, st)
    c.showPage(); c.save()
    return shapes

def svg_cut(shapes, path):
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">',
           '<g fill="none" stroke="#ff00ff" stroke-width="0.1" id="CutContour">']
    if LASER:   # warstwa niebieska = tylko do wyrównania (w XCS: wyłączyć z obróbki), czerwona = cięcie
        out[1] = '<g fill="none" stroke="#ff0000" stroke-width="0.1" id="CIECIE">'
        out.insert(1, '<g fill="none" stroke="#0000ff" stroke-width="0.25" id="WYROWNANIE-nie-ciac">' + ''.join(
            f'<path d="M{x - CROSS/2:.2f} {H - y:.2f}H{x + CROSS/2:.2f}M{x:.2f} {H - y - CROSS/2:.2f}V{H - y + CROSS/2:.2f}"/>' for x, y in crosses()) + '</g>')
    if OPOS:
        out.insert(1, '<g fill="#000" id="OPOS">' + ''.join(f'<rect x="{x:.3f}" y="{H - y - OPOS_SIZE:.3f}" width="{OPOS_SIZE}" height="{OPOS_SIZE}"/>' for x, y in opos_marks()) + '</g>')
    for st in shapes:
        if st[0] == 'rr':
            _, x, y, w, h, r = st
            out.append(f'<rect x="{x:.3f}" y="{H - y - h:.3f}" width="{w}" height="{h}" rx="{r}"/>')
        else:
            _, cx, cy, r = st
            out.append(f'<circle cx="{cx:.3f}" cy="{H - cy:.3f}" r="{r}"/>')
    out.append('</g></svg>')
    pathlib.Path(path).write_text('\n'.join(out))

if __name__ == '__main__':
    if LASER:
        b = 'naklejki-laser-30x40'
        shapes = build(OUT / f'{b}-DRUK-UV.pdf', cut=False, marks=True)
        svg_cut(shapes, OUT / f'{b}-CIECIE-xtool.svg')
        build(OUT / f'{b}-podglad.pdf', marks=True)
        subprocess.run(['pdftoppm', '-png', '-r', '120', '-singlefile', str(OUT / f'{b}-podglad.pdf'), str(OUT / f'{b}-podglad')], check=True)
        (OUT / f'{b}-podglad.pdf').unlink()
        print('ok laser', OUT); sys.exit()
    if OPOS:
        b = 'naklejki-opos-30x40'
        shapes = build(OUT / f'{b}-DRUK-UV.pdf', cut=False, marks=True)          # do drukarki UV
        build(OUT / f'{b}-CIECIE-summa.pdf', art=False, marks=True)               # do GoSign / Cutter Control
        build(OUT / f'{b}-podglad.pdf', marks=True)
        svg_cut(shapes, OUT / f'{b}-CIECIE-summa.svg')
        subprocess.run(['pdftoppm', '-png', '-r', '120', '-singlefile', str(OUT / f'{b}-podglad.pdf'), str(OUT / f'{b}-podglad')], check=True)
        (OUT / f'{b}-podglad.pdf').unlink()
        print('ok opos', OUT, opos_marks()); sys.exit()
    b = 'naklejki-arkusz-30x40'
    shapes = build(OUT / f'{b}-druk+ciecie.pdf')
    build(OUT / f'{b}-druk.pdf', cut=False)
    build(OUT / f'{b}-ciecie.pdf', art=False)
    svg_cut(shapes, OUT / f'{b}-ciecie.svg')
    subprocess.run(['pdftoppm', '-png', '-r', '60', '-singlefile', str(OUT / f'{b}-druk+ciecie.pdf'), str(OUT / 'naklejki-podglad')], check=True)
    from collections import Counter
    print('ok', OUT, Counter(it[0] for it, *_ in layout()))
