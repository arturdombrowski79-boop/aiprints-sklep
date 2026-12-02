#!/usr/bin/env python3
"""Pliki produkcyjne: gotowe prezenty Dzień Babci i Dziadka (AiPrints.pl).
CZERWONY (#ff0000, 0.1 mm) = cięcie, NIEBIESKI wypełniony (#0000ff) = grawer, szary = opis (nie wycinać).
Tekst zamieniony na krzywe – plik nie wymaga fontów."""
import math, os, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.varLib import instancer

F = '/tmp/fonts/'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/out/gotowe-prezenty'
os.makedirs(OUT, exist_ok=True)

def load(path, wght=None):
    f = TTFont(path)
    if wght and 'fvar' in f:
        f = instancer.instantiateVariableFont(f, {'wght': wght})
    return f

SCRIPT = load(F + 'GreatVibes-Regular.ttf')
SANS = load(F + 'InterTight%5Bwght%5D.ttf', 600)
SERIF = load(F + 'InstrumentSerif-Regular.ttf')

def text_path(font, s, size_mm, cx, baseline, tracking=0.0, mirror=False):
    """Ścieżka SVG tekstu wyśrodkowanego na cx (mm), linia bazowa y (mm). size_mm = wysokość em."""
    gs = font.getGlyphSet(); cmap = font.getBestCmap(); upm = font['head'].unitsPerEm
    hmtx = font['hmtx']; sc = size_mm / upm
    names = [cmap.get(ord(c), '.notdef') for c in s]
    adv = [hmtx[n][0] for n in names]
    # kerning (prosty, z GPOS pomijamy – wystarczy)
    total = sum(adv) * sc + tracking * size_mm * (len(s) - 1)
    x = cx - total / 2
    pen = SVGPathPen(gs)
    for n, a in zip(names, adv):
        m = (sc, 0, 0, -sc, x, baseline)
        if mirror:
            pass
        gs[n].draw(TransformPen(pen, m))
        x += a * sc + tracking * size_mm
    return pen.getCommands(), total

def heart(cx, cy, w):
    """Serce o szerokości w (mm), środek (cx, cy). Zwraca path d i wysokość."""
    pts = []
    for i in range(361):
        t = math.radians(i)
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((x, y))
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    s = w / (max(xs) - min(xs)); h = (max(ys) - min(ys)) * s
    ymid = (max(ys) + min(ys)) / 2
    d = 'M ' + ' L '.join(f'{cx + x * s:.3f} {cy - (y - ymid) * s:.3f}' for x, y in pts) + ' Z'
    return d, h, s, ymid

def svg(name, w, h, body, note):
    with open(os.path.join(OUT, name), 'w') as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">\n')
        f.write(f'<!-- {note} -->\n{body}\n</svg>\n')

CUT = 'fill="none" stroke="#ff0000" stroke-width="0.1"'
ENG = 'fill="#0000ff" stroke="none"'
def circle(cx, cy, r, style=CUT):
    return f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r}" {style}/>'
def p(d, style=ENG):
    return f'<path d="{d}" {style}/>'
def note(x, y, s):
    return f'<text x="{x}" y="{y}" font-family="Arial" font-size="3.2" fill="#888">{s}</text>'

# ---------- 1. Serce z zawieszką 110 mm, sklejka 3 mm ----------
def serce(slug, l1, l2, l3):
    W, H = 130, 135
    cx, cy = 65, 62
    d, hh, s, _ = heart(cx, cy, 110)
    body = [p(d, CUT), circle(cx, cy - hh / 2 + 14, 2.5)]
    t, _ = text_path(SANS, l1, 6.2, cx, cy - 14, tracking=0.18); body.append(p(t))
    t, _ = text_path(SCRIPT, l2, 20, cx, cy + 3); body.append(p(t))
    t, _ = text_path(SANS, l3, 5, cx, cy + 13, tracking=0.18); body.append(p(t))
    dh, _, _, _ = heart(cx, cy + 22, 6); body.append(p(dh))
    body.append(note(4, H - 4, f'{slug}: sklejka 3 mm, 110 mm, otwór Ø5 na wstążkę'))
    svg(f'{slug}.svg', W, H, '\n'.join(body), 'serce sklejka 3 mm – CZERWONY cięcie, NIEBIESKI grawer')

serce('serce-najlepsza-babcia', 'NAJLEPSZA', 'Babcia', 'NA ŚWIECIE')
serce('serce-najlepszy-dziadek', 'NAJLEPSZY', 'Dziadek', 'NA ŚWIECIE')

# ---------- 2. Brelok 62×26 mm, sklejka/dąb 3 mm ----------
def brelok(slug, l1, l2):
    W, H = 80, 42
    x0, y0, bw, bh, r = 9, 6, 62, 26, 6
    d = (f'M {x0+r} {y0} L {x0+bw-r} {y0} A {r} {r} 0 0 1 {x0+bw} {y0+r} L {x0+bw} {y0+bh-r} '
         f'A {r} {r} 0 0 1 {x0+bw-r} {y0+bh} L {x0+r} {y0+bh} A {r} {r} 0 0 1 {x0} {y0+bh-r} '
         f'L {x0} {y0+r} A {r} {r} 0 0 1 {x0+r} {y0} Z')
    body = [p(d, CUT), circle(x0 + 7, y0 + bh / 2, 2.25)]
    cx = x0 + 7 + (bw - 7) / 2 + 2
    t, _ = text_path(SANS, l1, 4.6, cx, y0 + 10.5, tracking=0.22); body.append(p(t))
    t, _ = text_path(SCRIPT, l2, 12.5, cx, y0 + 21.5); body.append(p(t))
    body.append(note(2, H - 3, f'{slug}: 62x26 mm, sklejka lub dąb 3 mm, otwór Ø4,5 na kółko.'))
    svg(f'{slug}.svg', W, H, '\n'.join(body), 'brelok – CZERWONY cięcie, NIEBIESKI grawer')

brelok('brelok-super-dziadek', 'SUPER', 'Dziadek')
brelok('brelok-super-babcia', 'SUPER', 'Babcia')

# arkusz brelokow 300×200 (sklejka) – 4 kolumny × 6 rzędów = 24 szt. mix
def arkusz_breloki():
    W, H = 300, 200
    body = []
    for row in range(6):
        for col in range(4):
            l2 = 'Dziadek' if (row + col) % 2 == 0 else 'Babcia'
            ox, oy = 6 + col * 72, 6 + row * 31
            x0, y0, bw, bh, r = ox, oy, 66, 26, 6
            d = (f'M {x0+r} {y0} L {x0+bw-r} {y0} A {r} {r} 0 0 1 {x0+bw} {y0+r} L {x0+bw} {y0+bh-r} '
                 f'A {r} {r} 0 0 1 {x0+bw-r} {y0+bh} L {x0+r} {y0+bh} A {r} {r} 0 0 1 {x0} {y0+bh-r} '
                 f'L {x0} {y0+r} A {r} {r} 0 0 1 {x0+r} {y0} Z')
            body += [p(d, CUT), circle(x0 + 7, y0 + bh / 2, 2.25)]
            cx = x0 + 7 + (bw - 7) / 2 + 2
            t, _ = text_path(SANS, 'SUPER', 4.6, cx, y0 + 10.5, tracking=0.22); body.append(p(t))
            t, _ = text_path(SCRIPT, l2, 12.5, cx, y0 + 21.5); body.append(p(t))
    svg('arkusz-breloki-24szt-300x200.svg', W, H, '\n'.join(body),
        'arkusz 300x200 sklejka 3 mm: 12x Super Dziadek + 12x Super Babcia (66x26). Najpierw grawer, potem cięcie.')
arkusz_breloki()

# ---------- 3. Deska „Kuchnia Babci” – tylko grawer, pole 180×110 ----------
def deska():
    W, H = 200, 135
    cx = 100
    body = [f'<rect x="10" y="8" width="180" height="110" fill="none" stroke="#888" stroke-width="0.2" stroke-dasharray="2 1"/>']
    t, _ = text_path(SANS, 'TU SMAKUJE NAJLEPIEJ', 5.5, cx, 40, tracking=0.3); body.append(p(t))
    t, _ = text_path(SCRIPT, 'Kuchnia Babci', 30, cx, 75); body.append(p(t))
    d, hh, _, _ = heart(cx, 93, 9); body.append(p(d))
    body.append(f'<path d="M 45 93 L 88 93 M 112 93 L 155 93" fill="none" stroke="#0000ff" stroke-width="0.5"/>')
    body.append(note(10, 128, 'tylko grawer; szary prostokąt = pole, nie grawerować'))
    svg('deska-kuchnia-babci-grawer.svg', W, H, '\n'.join(body), 'deska do krojenia – tylko grawer CO2, wyśrodkować na desce')
deska()

# ---------- 4. Lampka LED – płyta prostokątna 140×190 + stopka, pleksi 5 mm ----------
def lampka(slug, l1, l2, l3):
    W, H = 160, 230
    ox, oy = 10, 10
    plate = (f'M {ox+11} {oy+200} L {ox+11} {oy+190} L {ox} {oy+190} L {ox} {oy+12} A 12 12 0 0 1 {ox+12} {oy} '
             f'L {ox+128} {oy} A 12 12 0 0 1 {ox+140} {oy+12} L {ox+140} {oy+190} L {ox+129} {oy+190} L {ox+129} {oy+200} Z')
    cx = ox + 70
    eng = []
    d, hh, _, _ = heart(cx, oy + 62, 42)
    d2, _, _, _ = heart(cx, oy + 62, 36)
    eng.append(f'<path d="{d}" fill="none" stroke="#0000ff" stroke-width="1.2"/>')
    eng.append(f'<path d="{d2}" fill="none" stroke="#0000ff" stroke-width="0.5"/>')
    t, _ = text_path(SANS, l1, 7, cx, oy + 112, tracking=0.25); eng.append(p(t))
    t, _ = text_path(SCRIPT, l2, 30, cx, oy + 138); eng.append(p(t))
    t, _ = text_path(SERIF, l3, 8.5, cx, oy + 160); eng.append(p(t))
    # lustro całego graweru względem pionowej osi płyty (grawer od tyłu)
    mirror = f'<g transform="translate({2*cx} 0) scale(-1 1)">' + '\n'.join(eng) + '</g>'
    body = [p(plate, CUT), mirror,
            note(4, 223, f'{slug}: pleksi 5 mm; grawer już w lustrze – od tyłu')]
    svg(f'{slug}.svg', W, H, '\n'.join(body), 'lampka LED – CZERWONY cięcie, NIEBIESKI grawer (lustro, od tyłu)')

lampka('lampka-dla-babci', 'DLA CIEBIE', 'Babciu', 'dziękujemy, że jesteś')
lampka('lampka-dla-dziadka', 'DLA CIEBIE', 'Dziadku', 'dziękujemy, że jesteś')

# ---------- 5. Kubek – nadruk sublimacyjny 200×85 mm, PNG 300 dpi ----------
def kubek(slug, l1, l2, l3, color):
    W, H = 200, 85
    body = [f'<rect width="{W}" height="{H}" fill="#ffffff"/>']
    for cx in (50, 150):  # dwie strony kubka
        t, _ = text_path(SANS, l1, 6, cx, 30, tracking=0.25); body.append(f'<path d="{t}" fill="#121110"/>')
        t, _ = text_path(SCRIPT, l2, 24, cx, 53); body.append(f'<path d="{t}" fill="{color}"/>')
        t, _ = text_path(SANS, l3, 5, cx, 65, tracking=0.25); body.append(f'<path d="{t}" fill="#121110"/>')
        d, _, _, _ = heart(cx, 73.5, 5); body.append(f'<path d="{d}" fill="{color}"/>')
    path = os.path.join(OUT, f'{slug}.svg')
    with open(path, 'w') as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">' + ''.join(body) + '</svg>')
    os.system(f'rsvg-convert -d 300 -p 300 -w {round(W/25.4*300)} -h {round(H/25.4*300)} "{path}" -o "{OUT}/{slug}-300dpi.png"')
    os.remove(path)

kubek('kubek-najlepsza-babcia', 'NAJLEPSZA', 'Babcia', 'NA ŚWIECIE', '#d1196f')
kubek('kubek-najlepszy-dziadek', 'NAJLEPSZY', 'Dziadek', 'NA ŚWIECIE', '#00a6dd')
print('ok', sorted(os.listdir(OUT)))
