"""Tablica B 160×120 cm – pliki do cięcia 1:1 (mm). Układ identyczny jak w tablica.py (wariant B).
Wynik w OUT: plyta.svg (obrys + otwory), litery-*.svg (każdy wiersz osobno, w miejscu),
kwadraty-{C,M,Y,K}.svg, szablon-1do1.pdf/.svg (całość do wydruku/plotera), wymiary.txt.
Użycie: python3 tablica_ciecie.py <out_dir>"""
import sys, os, re
from PIL import ImageFont, Image, ImageDraw
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
REPO = os.path.dirname(os.path.abspath(__file__)) + '/../..'
W, H = 761, 571                      # px w tablica.py
K = 1600 / W                         # mm na px
PW, PH = 1600, 1200                  # płyta mm
U = W * 0.74; OY = (H - U) / 2
cx = W / 2
IS = '/tmp/teczka/fonts/is.ttf'; OUTFIT = '/tmp/tab/fonts/Outfit%5Bwght%5D.ttf'

def load(path, wght=None):
    f = TTFont(path)
    if wght and 'fvar' in f: f = instancer.instantiateVariableFont(f, {'wght': wght})
    return f

def pil_font(path, size, wght=None):
    f = ImageFont.truetype(path, size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f

def text_paths(tt, pf, s, cxp, ytop, size, track=0):
    """Ścieżki glifów (mm) – pozycje jak w PIL (text_c z tablica.py)."""
    d = ImageDraw.Draw(Image.new('L', (10, 10)))
    gs = tt.getGlyphSet(); cmap = tt.getBestCmap(); upm = tt['head'].unitsPerEm
    asc = pf.getmetrics()[0]; base = ytop + asc
    if track:
        ws = [d.textlength(ch, font=pf) for ch in s]; tw = sum(ws) + track * (len(s) - 1)
        xs = []; x = cxp - tw / 2
        for w in ws: xs.append(x); x += w + track
    else:
        tw = d.textlength(s, font=pf); x0 = cxp - tw / 2
        xs = [x0 + d.textlength(s[:i], font=pf) for i in range(len(s))]
    out = []; sc = size / upm
    for ch, x in zip(s, xs):
        if ch == ' ': continue
        g = cmap.get(ord(ch)); pen = SVGPathPen(gs)
        tp = TransformPen(pen, (sc * K, 0, 0, -sc * K, x * K, base * K))
        gs[g].draw(tp); p = pen.getCommands()
        if p: out.append((ch, p))
    return out

def bbox_of(tt, s, size):
    gs = tt.getGlyphSet(); cmap = tt.getBestCmap(); upm = tt['head'].unitsPerEm
    ys = []
    for ch in s:
        if ch == ' ': continue
        bp = BoundsPen(gs); gs[cmap[ord(ch)]].draw(bp)
        if bp.bounds: ys += [bp.bounds[1], bp.bounds[3]]
    return min(ys) * size / upm * K, max(ys) * size / upm * K

# --- logo (wg tablica.py: lw = 0.78 W, ly = OY + 0.10 U), viewBox 1000×333
lw = W * 0.78; lsc = lw / 1000; lx = cx - lw / 2; ly = OY + U * 0.10
lh = 333 * lsc; yb = ly + lh
svg = open(REPO + '/public/img/logo.svg').read()
logo_black = re.findall(r'<(?:path|circle)[^>]*/>', svg.split('</g>')[0])
rects = re.findall(r'<rect[^>]*/>', svg)
col_of = {'#00b9ef': 'C', '#ec008c': 'M', '#ffda00': 'Y', '#050505': 'K'}
T = f'translate({lx*K:.3f},{ly*K:.3f}) scale({lsc*K:.5f})'

# --- napisy
tis = load(IS); touts = load(OUTFIT, 500)
s1 = int(U * 0.13); s2 = int(U * 0.05)
pf1 = pil_font(IS, s1); pf2 = pil_font(OUTFIT, s2, 500)
rows = {
    '2-pracownia-druku': text_paths(tis, pf1, 'pracownia druku', cx, yb + U * 0.03, s1),
    '3-i-personalizacji': text_paths(tis, pf1, 'i personalizacji', cx, yb + U * 0.03 + U * 0.13, s1),
    '4-uslugi': text_paths(touts, pf2, 'PREZENTY · GRAWER · FINE ART · DRUK 3D', cx, yb + U * 0.36, s2, track=int(U * 0.008)),
}

def doc(body, extra=''):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{PW}mm" height="{PH}mm" viewBox="0 0 {PW} {PH}">\n'
            f'{extra}{body}\n</svg>\n')

plate = f'<rect x="0" y="0" width="{PW}" height="{PH}" fill="none" stroke="#ff0000" stroke-width="0.5"/>'
INSET, HOLE = 50, 12                 # środek otworu 50 mm od krawędzi, Ø12 mm (dystans 25×30, trzpień Ø9,5 + luz na rozszerzalność pleksi)
holes_xy = [(INSET, INSET), (PW / 2, INSET), (PW - INSET, INSET), (INSET, PH - INSET), (PW / 2, PH - INSET), (PW - INSET, PH - INSET)]
holes = ''.join(f'<circle cx="{x}" cy="{y}" r="{HOLE/2}" fill="none" stroke="#ff0000" stroke-width="0.5"/>' for x, y in holes_xy)
open(f'{OUT}/plyta-1600x1200-otwory.svg', 'w').write(doc(plate + holes))

def cut(paths, color='#000000'):
    return ''.join(f'<path d="{p}" fill="none" stroke="{color}" stroke-width="0.2"/>' for _, p in paths)

# logo czarne (litery) i kwadraty
logo_cut = '<g transform="%s">%s</g>' % (T, ''.join(re.sub(r'/>$', ' fill="none" stroke="#000" stroke-width="2"/>', e) for e in logo_black))
open(f'{OUT}/litery-1-logo-AiPrints.svg', 'w').write(doc(logo_cut))
for code in 'CMYK':
    rs = [r for r in rects if col_of.get(re.search(r'fill="([^"]+)"', r).group(1)) == code]
    body = '<g transform="%s">%s</g>' % (T, ''.join(re.sub(r'fill="[^"]+"', 'fill="none" stroke="#000" stroke-width="2"', r) for r in rs))
    open(f'{OUT}/kwadrat-{code}.svg', 'w').write(doc(body))
for name, ps in rows.items():
    open(f'{OUT}/litery-{name}.svg', 'w').write(doc(cut(ps)))

# szablon 1:1 – całość, pełne kształty (do wydruku pod płytą albo do wycięcia z folii)
full = (plate + holes + '<g transform="%s">%s</g>' % (T, ''.join(re.sub(r'/>$', ' fill="#000"/>', e) for e in logo_black))
        + '<g transform="%s">%s</g>' % (T, ''.join(rects))
        + ''.join(f'<path d="{p}" fill="#000"/>' for ps in rows.values() for _, p in ps))
marks = ''.join(f'<line x1="{x}" y1="0" x2="{x}" y2="15" stroke="#999" stroke-width="0.5"/><line x1="{x}" y1="{PH-15}" x2="{x}" y2="{PH}" stroke="#999" stroke-width="0.5"/>' for x in (PW/2,))
open(f'{OUT}/szablon-1do1.svg', 'w').write(doc(full + marks))

# wymiary
def rep():
    L = []
    lb_y = (min(float(v) for v in re.findall(r'(?<=[MLHVQCS ])\d+\.?\d*', '')) if False else None)
    L.append(f'Płyta: {PW} × {PH} mm, 6 otworów Ø{HOLE} mm, środki {INSET} mm od krawędzi (4 narożniki + środek góra/dół).')
    L.append(f'Logo AiPrints.pl: obszar {lw*K:.0f} × {lh*K:.0f} mm (viewBox), lewy górny róg logo: x={lx*K:.0f} mm, y={ly*K:.0f} mm od lewego górnego rogu płyty.')
    L.append(f'  wysokość „P” w „Prints”: {(263-141.5)*lsc*K:.0f} mm; kwadraty: ok. {34.5*lsc*K:.0f} × {35*lsc*K:.0f} mm.')
    for name, s, tt, size in (('pracownia druku', 'pracownia druku', tis, s1), ('i personalizacji', 'i personalizacji', tis, s1),
                              ('usługi', 'PREZENTY GRAWER FINE ART DRUK 3D', touts, s2)):
        lo, hi = bbox_of(tt, s, size)
        L.append(f'Wiersz „{name}”: wysokość od najniższego do najwyższego znaku {hi-lo:.0f} mm.')
    xh = bbox_of(tis, 'x', s1); ch = bbox_of(touts, 'H', s2)
    L.append(f'  wysokość małej litery (x) w „pracownia…”: {xh[1]-xh[0]:.0f} mm; wielkie litery w linijce usług: {ch[1]-ch[0]:.0f} mm.')
    for name, ps in rows.items():
        xs = [float(v) for _, p in ps for v in re.findall(r'[-\d.]+', p)[0::2]]
        ys = [float(v) for _, p in ps for v in re.findall(r'[-\d.]+', p)[1::2]]
        L.append(f'{name}: x {min(xs):.0f}–{max(xs):.0f} mm (szer. {max(xs)-min(xs):.0f}), y {min(ys):.0f}–{max(ys):.0f} mm od góry płyty, {len(ps)} elementów.')
    return '\n'.join(L)
open(f'{OUT}/wymiary.txt', 'w').write(rep() + '\n')
print(rep())

# kwadraty logo nachodzą na siebie (M na Y, K na M) – wersja „na płasko”: dolny kwadrat z wycięciem pod górny
from shapely.geometry import box
def rect_mm(r):
    g = lambda k: float(re.search(k + r'="([\d.]+)"', r).group(1))
    x, y, w, h = g('x'), g('y'), g('width'), g('height')
    return box(lx*K + x*lsc*K, ly*K + y*lsc*K, lx*K + (x+w)*lsc*K, ly*K + (y+h)*lsc*K)
R = {col_of[re.search(r'fill="([^"]+)"', r).group(1)]: rect_mm(r) for r in rects}
flat = {'C': R['C'], 'Y': R['Y'].difference(R['M']), 'M': R['M'].difference(R['K']), 'K': R['K']}
for code, g in flat.items():
    pts = ' '.join(f'{x:.2f},{y:.2f}' for x, y in g.exterior.coords)
    open(f'{OUT}/kwadrat-{code}.svg', 'w').write(doc(f'<polygon points="{pts}" fill="none" stroke="#000" stroke-width="0.2"/>'))
    b = g.bounds; print(f'kwadrat {code}: {b[2]-b[0]:.0f} × {b[3]-b[1]:.0f} mm, lewy górny róg x={b[0]:.0f} y={b[1]:.0f}')
