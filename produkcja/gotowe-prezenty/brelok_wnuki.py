#!/usr/bin/env python3
"""Brelok „Babcia / Dziadek + imiona wnuków” – własny projekt AiPrints (3.12.2026).

Użycie:
  python3 brelok_wnuki.py <plik.svg> "Babcia" "Zosia, Antek, Lena" [serce|tag]
  python3 brelok_wnuki.py --wzory <katalog>     # przykładowe pliki + podgląd PNG

SVG 1:1 w mm: CZERWONY = cięcie, NIEBIESKI = grawer, szary = opis (nie wycinać).
Tekst na krzywych – plik nie wymaga fontów. Materiał: sklejka lub dąb 3 mm; najpierw grawer, potem cięcie.
Fonty (google/fonts) w /tmp/fonts: GreatVibes-Regular.ttf, InterTight%5Bwght%5D.ttf.
"""
import math, os, subprocess, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.varLib import instancer

F = '/tmp/fonts/'
SCRIPT = TTFont(F + 'GreatVibes-Regular.ttf')
SANS = instancer.instantiateVariableFont(TTFont(F + 'InterTight%5Bwght%5D.ttf'), {'wght': 600})
CUT = 'fill="none" stroke="#ff0000" stroke-width="0.1"'
ENG = 'fill="#0000ff" stroke="none"'


def width(font, s, size, tracking=0.0):
    cmap = font.getBestCmap(); hmtx = font['hmtx']; sc = size / font['head'].unitsPerEm
    return sum(hmtx[cmap.get(ord(c), '.notdef')][0] for c in s) * sc + tracking * size * (len(s) - 1)


def text_path(font, s, size, cx, base, tracking=0.0):
    gs = font.getGlyphSet(); cmap = font.getBestCmap(); hmtx = font['hmtx']
    sc = size / font['head'].unitsPerEm
    x = cx - width(font, s, size, tracking) / 2
    pen = SVGPathPen(gs)
    for c in s:
        n = cmap.get(ord(c), '.notdef')
        gs[n].draw(TransformPen(pen, (sc, 0, 0, -sc, x, base)))
        x += hmtx[n][0] * sc + tracking * size
    return pen.getCommands()


def heart_pts(cx, cy, w):
    pts = []
    for i in range(721):
        t = math.radians(i / 2)
        pts.append((16 * math.sin(t) ** 3,
                    13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)))
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    s = w / (max(xs) - min(xs)); ym = (max(ys) + min(ys)) / 2
    return [(cx + x * s, cy - (y - ym) * s) for x, y in pts]


def span_at(pts, y):
    """Szerokość kształtu na wysokości y (mm) – najszerszy odcinek."""
    xs = []
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        if (y1 - y) * (y2 - y) <= 0 and y1 != y2:
            xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
    return (max(xs) - min(xs)) if len(xs) >= 2 else 0


def wrap(names, size, maxw_fn, y0, lh, maxlines=3):
    """Dzieli imiona na linie (separator ' · ') tak, by każda mieściła się w szerokości kształtu."""
    lines, cur = [], []
    for n in names:
        trial = ' · '.join(cur + [n])
        if cur and width(SANS, trial, size, 0.04) > maxw_fn(y0 + len(lines) * lh):
            lines.append(' · '.join(cur)); cur = [n]
        else:
            cur.append(n)
    if cur: lines.append(' · '.join(cur))
    ok = len(lines) <= maxlines and all(width(SANS, l, size, 0.04) <= maxw_fn(y0 + i * lh) for i, l in enumerate(lines))
    return lines, ok


def brelok(out, tytul, imiona, ksztalt='serce'):
    names = [n.strip() for n in imiona.replace(';', ',').split(',') if n.strip()]
    body = []
    if ksztalt == 'serce':
        W, H, cx, cy, hw = 76, 72, 38, 34, 60
        pts = heart_pts(cx, cy, hw)
        body.append(f'<path d="M {" L ".join(f"{x:.3f} {y:.3f}" for x, y in pts)} Z" {CUT}/>')
        top = min(y for _, y in pts)
        body.append(f'<circle cx="{cx - hw * 0.25:.2f}" cy="{top + 7.2:.2f}" r="2.25" {CUT}/>')  # otwór Ø4,5 w lewym „uszku”
        t_base = cy - 3
        maxw = lambda y: span_at(pts, y - 1.2) - 7
        n_base, t_size = cy + 4.5, 14
    else:  # tag 70×34, otwór po lewej
        W, H, x0, y0, bw, bh, r = 84, 50, 7, 8, 70, 34, 7
        d = (f'M {x0+r} {y0} L {x0+bw-r} {y0} A {r} {r} 0 0 1 {x0+bw} {y0+r} L {x0+bw} {y0+bh-r} '
             f'A {r} {r} 0 0 1 {x0+bw-r} {y0+bh} L {x0+r} {y0+bh} A {r} {r} 0 0 1 {x0} {y0+bh-r} '
             f'L {x0} {y0+r} A {r} {r} 0 0 1 {x0+r} {y0} Z')
        body += [f'<path d="{d}" {CUT}/>', f'<circle cx="{x0 + 7}" cy="{y0 + bh / 2}" r="2.25" {CUT}/>']
        cx = x0 + 14 + (bw - 14) / 2
        t_base, n_base, t_size = y0 + 16.5, y0 + 24, 15
        maxw = lambda y: bw - 18
    # tytuł (Babcia / Dziadek) – pisany
    tw = width(SCRIPT, tytul, t_size)
    lim = maxw(t_base - 4) + 4
    if tw > lim: t_size *= lim / tw
    body.append(f'<path d="{text_path(SCRIPT, tytul, t_size, cx, t_base)}" {ENG}/>')
    # imiona – dobór rozmiaru 4,2 → 2,8 mm
    size = 4.2
    while True:
        lh = size * 1.32
        lines, ok = wrap(names, size, maxw, n_base, lh)
        if ok or size <= 2.8: break
        size -= 0.1
    if not ok:
        raise SystemExit(f'Za dużo imion na {ksztalt}: {imiona!r} – podziel na 2 breloki albo wybierz tag.')
    for i, l in enumerate(lines):
        body.append(f'<path d="{text_path(SANS, l, size, cx, n_base + i * lh, 0.04)}" {ENG}/>')
    # małe serduszko pod imionami (tylko gdy jest miejsce)
    yh = n_base + len(lines) * lh + 1.2
    if ksztalt == 'tag' and yh < 8 + 34 - 3:
        hp = heart_pts(cx, yh, 3.2)
        body.append(f'<path d="M {" L ".join(f"{x:.3f} {y:.3f}" for x, y in hp)} Z" {ENG}/>')
    note = f'{tytul}: {", ".join(names)} – {ksztalt}, 3 mm, imiona {size:.1f} mm, otwór Ø4,5'
    body.append(f'<text x="2" y="{H - 2}" font-family="Arial" font-size="2.6" fill="#888">{note}</text>')
    with open(out, 'w') as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">\n'
                f'<!-- brelok – CZERWONY cięcie, NIEBIESKI grawer -->\n' + '\n'.join(body) + '\n</svg>\n')
    return size, len(lines)


if __name__ == '__main__':
    if sys.argv[1] == '--wzory':
        o = sys.argv[2]; os.makedirs(o, exist_ok=True)
        wzory = [('babcia-serce-3', 'Babcia', 'Zosia, Antek, Lena', 'serce'),
                 ('babcia-serce-4', 'Babcia', 'Zosia, Antek, Lena, Kuba', 'serce'),
                 ('dziadek-serce-2', 'Dziadek', 'Kuba, Ola', 'serce'),
                 ('babcia-tag-4', 'Babcia', 'Zosia, Antek, Lena, Maja', 'tag'),
                 ('dziadek-tag-6', 'Dziadek', 'Zosia, Antek, Lena, Kuba, Ola, Staś', 'tag')]
        for slug, t, n, k in wzory:
            s, nl = brelok(f'{o}/brelok-wnuki-{slug}.svg', t, n, k)
            print(slug, f'imiona {s:.1f} mm, {nl} lin.')
            subprocess.run(['rsvg-convert', '-d', '300', '-p', '300', '-b', 'white',
                            f'{o}/brelok-wnuki-{slug}.svg', '-o', f'{o}/brelok-wnuki-{slug}.png'], check=True)
    else:
        print(brelok(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else 'serce'))
