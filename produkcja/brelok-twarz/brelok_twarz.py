#!/usr/bin/env python3
"""Brelok akrylowy z twarzą ze zdjęcia – druk UV + wycięcie laserem (9.12.2026).

Wejście: TIF/PNG z przezroczystym tłem (np. wycięte w Photoshopie). Skrypt:
  1) bierze z kanału alfa samą głowę (opcjonalnie ogranicza ją wielokątem --poly, np. żeby odciąć futro/ramiona),
  2) skaluje do zadanej wysokości (mm) w 720 dpi, zachowując przezroczystość i profil ICC z pliku,
  3) robi kontur cięcia odsunięty o --offset mm (domyślnie 1,5), z wygładzeniem wcięć, i uszko z otworem na kółko,
  4) zapisuje wszystko w TYM SAMYM układzie (lewy górny róg obszaru = 0,0, rozmiar obszaru identyczny).

Użycie:
  python3 brelok_twarz.py wejscie.tif katalog_wyj [--nazwa brelok-babcia] [--wys 55] [--offset 1.5]
        [--poly "x,y x,y ..."] [--otwor 4.5] [--uszko 9] [--uszko-x 0.45]
  --wys      całkowita wysokość breloka (kontur cięcia z uszkiem) w mm
  --poly     wielokąt w pikselach pliku wejściowego – zostaje tylko to, co w środku (i ma alfę)
  --uszko-x  położenie uszka w poziomie: 0 = lewa krawędź, 1 = prawa (szuka najwyższego punktu w tym miejscu)

Wyjście (<nazwa>-…):
  kolor.tif / kolor.png  RGBA 720 dpi, przezroczyste tło, profil ICC z oryginału – warstwa kolorowa
  bialy.tif / bialy.png  maska białego podkładu (czarne = drukuj biały), ściśnięta o 0,07 mm
  uv.pdf                 PDF 1:1: kolor z przezroczystością (strona 1) + biały jako czarna maska (strona 2)
  ciecie.svg             laser: kontur + otwór (czerwone, 0,1 mm), znaczniki narożne (zielone – nie ciąć)
  podglad.png            podgląd na przezroczystym akrylu
Znaczniki narożne są też w kolor.* (czarne, 0,3 mm) – do spasowania druku z kamerą lasera.
"""
import argparse, io, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageCms
from shapely.geometry import Polygon, Point, MultiPolygon, box
from shapely.ops import unary_union

DPI = 720
MM = DPI / 25.4
MARGIN = 6.0  # mm wokół konturu (w tym znaczniki narożne)


def biggest(g):
    return max(g.geoms, key=lambda p: p.area) if isinstance(g, MultiPolygon) else g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('out')
    ap.add_argument('--nazwa', default='brelok-twarz')
    ap.add_argument('--wys', type=float, default=55)
    ap.add_argument('--offset', type=float, default=1.5)
    ap.add_argument('--poly', default='')
    ap.add_argument('--otwor', type=float, default=4.5)
    ap.add_argument('--uszko', type=float, default=9.0)
    ap.add_argument('--uszko-x', type=float, default=0.45)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    base = os.path.join(a.out, a.nazwa)

    im = Image.open(a.src)
    icc = im.info.get('icc_profile')
    im = im.convert('RGBA')
    A = np.array(im.getchannel('A'))
    if a.poly:
        pts = [tuple(map(float, p.split(','))) for p in a.poly.split()]
        pm = Image.new('L', im.size, 0); ImageDraw.Draw(pm).polygon(pts, fill=255)
        pm = pm.filter(ImageFilter.GaussianBlur(1.5))          # miękka (antyaliasowana) krawędź cięcia wielokątem
        A = (A.astype(np.uint16) * np.array(pm) // 255).astype(np.uint8)
    ys, xs = np.where(A > 8)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    rgba = np.array(im)[y0:y1, x0:x1].copy(); rgba[..., 3] = A[y0:y1, x0:x1]

    # kształt grafiki (wektor) w pikselach źródła → mm po skalowaniu
    bin_ = (rgba[..., 3] > 127).astype(np.uint8)
    cs, _ = cv2.findContours(bin_, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    art = unary_union([Polygon(c[:, 0, :]).buffer(0) for c in cs if len(c) > 20])
    art = biggest(art)

    # skala: dobieramy tak, żeby cały kontur z uszkiem miał --wys mm (2 iteracje wystarczą)
    def outline(s):
        g = Polygon([(x * s, y * s) for x, y in art.exterior.coords])
        o = a.offset
        c = g.buffer(o + 2.0, quad_segs=24).buffer(-2.0, quad_segs=24)   # odsunięcie + zamknięcie wcięć < 4 mm
        c = biggest(c.buffer(0))
        minx, miny, maxx, maxy = c.bounds
        ux = minx + a.uszko_x * (maxx - minx)
        # najwyższy punkt konturu przy ux
        line = box(ux - 0.01, miny - 1, ux + 0.01, maxy + 1).intersection(c)
        top = line.bounds[1]
        r = a.uszko / 2
        cy = top - r + 2.2                                   # uszko wchodzi ~2 mm w kontur
        tab = Point(ux, cy).buffer(r, quad_segs=32)
        c = unary_union([c, tab]).buffer(1.2, quad_segs=24).buffer(-1.2, quad_segs=24)   # łagodne przejście
        return Polygon(biggest(c).exterior).simplify(0.02), (ux, cy)

    s = a.wys / (art.bounds[3] - art.bounds[1]) * 0.85
    for _ in range(4):
        cut, hole = outline(s)
        s *= a.wys / (cut.bounds[3] - cut.bounds[1])
    cut, hole = outline(s)
    minx, miny, maxx, maxy = cut.bounds
    dx, dy = MARGIN - minx, MARGIN - miny
    W, H = maxx - minx + 2 * MARGIN, maxy - miny + 2 * MARGIN
    hx, hy = hole[0] + dx, hole[1] + dy
    Wpx, Hpx = round(W * MM), round(H * MM)
    src_dpi = 25.4 / s
    print(f'brelok {maxx-minx:.1f} × {maxy-miny:.1f} mm, obszar {W:.1f} × {H:.1f} mm, '
          f'rozdzielczość źródła w druku {src_dpi:.0f} dpi')

    # warstwa kolorowa 720 dpi (premultiplied – bez obwódek przy skalowaniu)
    sc = s * MM
    tw, th = round(rgba.shape[1] * sc), round(rgba.shape[0] * sc)
    f = rgba.astype(np.float32) / 255
    pm = np.dstack([f[..., :3] * f[..., 3:], f[..., 3:]])
    pm = cv2.resize(pm, (tw, th), interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_CUBIC).clip(0, 1)
    al = pm[..., 3:]
    rgb = np.where(al > 1e-4, pm[..., :3] / np.maximum(al, 1e-4), 0).clip(0, 1)
    art_img = Image.fromarray((np.dstack([rgb, al]) * 255).round().astype(np.uint8), 'RGBA')
    color = Image.new('RGBA', (Wpx, Hpx), (0, 0, 0, 0))
    ox, oy = round(dx * MM), round(dy * MM)
    color.alpha_composite(art_img, (ox, oy))

    # znaczniki narożne (L, 4 mm, 0,3 mm) – w rogach obszaru, 1,5 mm od krawędzi
    marks = []
    for cx, cy, sx, sy in [(1.5, 1.5, 1, 1), (W - 1.5, 1.5, -1, 1), (1.5, H - 1.5, 1, -1), (W - 1.5, H - 1.5, -1, -1)]:
        marks.append([(cx + sx * 4, cy), (cx, cy), (cx, cy + sy * 4)])
    d = ImageDraw.Draw(color)
    for m in marks:
        d.line([(x * MM, y * MM) for x, y in m], fill=(0, 0, 0, 255), width=round(0.3 * MM), joint='curve')

    # biały podkład = alfa grafiki > 50 %, ściśnięty o 0,07 mm (2 px)
    wm = (np.array(color.getchannel('A')) > 127).astype(np.uint8) * 255
    for m in marks:   # bez białego pod znacznikami
        pass
    wmask = Image.fromarray(wm).filter(ImageFilter.MinFilter(5))
    wmask_np = np.array(wmask)
    # wyczyść znaczniki z białego
    clr = Image.new('L', (Wpx, Hpx), 0); dc = ImageDraw.Draw(clr)
    for m in marks:
        dc.line([(x * MM, y * MM) for x, y in m], fill=255, width=round(0.8 * MM))
    wmask_np[np.array(clr) > 0] = 0
    white = Image.fromarray(255 - wmask_np, 'L')          # czarne = drukuj biały

    kw = dict(dpi=(DPI, DPI))
    if icc: kw['icc_profile'] = icc
    color.save(base + '-kolor.tif', compression='tiff_lzw', **kw)
    color.save(base + '-kolor.png', **kw)
    white.save(base + '-bialy.tif', compression='tiff_lzw', dpi=(DPI, DPI))
    white.save(base + '-bialy.png', dpi=(DPI, DPI))

    # PDF 1:1 (reportlab: punkty, oś Y od dołu)
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import mm
    from reportlab.lib.utils import ImageReader
    pdf = canvas.Canvas(base + '-uv.pdf', pagesize=(W * mm, H * mm))
    pdf.setTitle(f'{a.nazwa} – druk UV 1:1')
    pdf.drawImage(ImageReader(color), 0, 0, W * mm, H * mm, mask='auto')
    pdf.showPage()
    wb = Image.new('RGBA', (Wpx, Hpx), (0, 0, 0, 0)); wb.putalpha(Image.fromarray(wmask_np))
    pdf.drawImage(ImageReader(wb), 0, 0, W * mm, H * mm, mask='auto')
    pdf.setFont('Helvetica', 5); pdf.drawString(2 * mm, 0.6 * mm, 'strona 2: bialy podklad (czarne = bialy)')
    pdf.showPage(); pdf.save()

    # SVG cięcia
    pts = ' L '.join(f'{x + dx:.3f} {y + dy:.3f}' for x, y in list(cut.exterior.coords)[:-1])
    mk = '\n'.join(f'<polyline points="{" ".join(f"{x:.2f},{y:.2f}" for x, y in m)}" fill="none" stroke="#00a000" stroke-width="0.3"/>' for m in marks)
    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{W:.3f}mm" height="{H:.3f}mm" viewBox="0 0 {W:.3f} {H:.3f}">
<!-- {a.nazwa}: ciecie lasera (czerwone 0,1 mm), akryl 3 mm. Zielone znaczniki = spasowanie z drukiem, NIE CIAC. -->
<g id="znaczniki-nie-ciac">
{mk}
</g>
<g id="ciecie" fill="none" stroke="#ff0000" stroke-width="0.1">
<path d="M {pts} Z"/>
<circle cx="{hx:.3f}" cy="{hy:.3f}" r="{a.otwor / 2:.3f}"/>
</g>
</svg>
'''
    open(base + '-ciecie.svg', 'w').write(svg)

    # podgląd: akryl przezroczysty (lekko niebieskawy z refleksem) na szarym tle, kontur i otwór
    P = 12  # px/mm podglądu
    bg = Image.new('RGBA', (round(W * P), round(H * P)), (226, 228, 232, 255))
    acr = Image.new('L', bg.size, 0); da = ImageDraw.Draw(acr)
    poly = [((x + dx) * P, (y + dy) * P) for x, y in cut.exterior.coords]
    da.polygon(poly, fill=255)
    da.ellipse([(hx - a.otwor / 2) * P, (hy - a.otwor / 2) * P, (hx + a.otwor / 2) * P, (hy + a.otwor / 2) * P], fill=0)
    sh = acr.filter(ImageFilter.GaussianBlur(6))
    shadow = Image.new('RGBA', bg.size, (0, 0, 0, 0)); shadow.putalpha(sh.point(lambda v: v * 0.25))
    bg.alpha_composite(shadow, (8, 10))
    glass = Image.new('RGBA', bg.size, (235, 245, 250, 0)); glass.putalpha(acr.point(lambda v: v * 0.45))
    bg.alpha_composite(glass)
    bg.alpha_composite(color.resize(bg.size, Image.LANCZOS))
    de = ImageDraw.Draw(bg)
    de.line(poly, fill=(120, 140, 160, 255), width=2)
    de.ellipse([(hx - a.otwor / 2) * P, (hy - a.otwor / 2) * P, (hx + a.otwor / 2) * P, (hy + a.otwor / 2) * P], outline=(120, 140, 160, 255), width=2)
    bg.convert('RGB').save(base + '-podglad.png')
    print('zapisano', base + '-*')


if __name__ == '__main__':
    main()
