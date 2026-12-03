#!/usr/bin/env python3
"""Brelok „Babcia / Dziadek + imiona wnuków” – pliki do DRUKU UV (3.12.2026).

Kolejność pracy: 1) laser tnie breloki (plik *-ciecie.svg) i ramkę-szablon z płyty (szablon *-rama.svg),
2) wkładamy wycięte breloki w ramkę na stole drukarki, 3) drukarka UV drukuje *-kolor.png na *-bialy.png (podkład).

Użycie:
  python3 brelok_uv.py <katalog> serce|tag "Babcia|Zosia, Antek, Lena" "Dziadek|Kuba, Ola" ...
     → arkusz z tyloma brelokami, ile podano (kolejne miejsca w ramce)
  python3 brelok_uv.py --wzory <katalog>

Wyjście (wszystko 1:1, ten sam układ współrzędnych – lewy górny róg arkusza = 0,0):
  arkusz-<ksztalt>-kolor.png   RGBA, 720 dpi, przezroczyste tło – warstwa kolorowa (CMYK z RIP-u)
  arkusz-<ksztalt>-bialy.png   maska białego podkładu (czarne = drukuj biały), 720 dpi
  arkusz-<ksztalt>-podglad.png podgląd: kolor na naturalnym drewnie + obrys
  arkusz-<ksztalt>-ciecie.svg  laser: obrysy breloków + otwory (czerwone) – tniemy z płyty 3 mm
  arkusz-<ksztalt>-rama.svg    laser: ramka-szablon (gniazda +0,3 mm luzu, narożnik bazowy) – z płyty 3 mm
  arkusz-<ksztalt>-uv.pdf      PDF 1:1 z warstwą kolorową (dla RIP-ów, które wolą PDF)
Styl „kolor”: imię rodzica (Babcia/Dziadek) w różu marki, imiona w grafitowym, serduszka w kolorach C/M/Y.
Biały podkład tylko pod nadrukiem (drewno/bambus) – na białym akrylu można go wyłączyć w RIP-ie.
"""
import os, re, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brelok_wnuki as B

SHEET_W, SHEET_H = 290, 390        # pole zadruku drukarki UV (arkusz 30×40, i3200)
MARGIN, GAP = 12, 6                # od krawędzi ramki / między brelokami
DPI = 720
ROSE, INK = '#d6246e', '#2b2b30'   # magenta marki, grafit
DECOR = ['#00a3e0', '#d6246e', '#ffcc00']


def parts(tytul, imiona, ksztalt):
    """Generuje brelok przez brelok_wnuki i rozbiera SVG na: cięcie, tytuł, imiona; zwraca też rozmiar pola."""
    tmp = tempfile.mktemp(suffix='.svg')
    B.brelok(tmp, tytul, imiona, ksztalt)
    s = open(tmp).read(); os.remove(tmp)
    W, H = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', s).groups())
    cut = re.findall(r'<(?:path|circle)[^>]*stroke="#ff0000"[^>]*/>', s)
    eng = re.findall(r'<path d="([^"]+)" fill="#0000ff"', s)
    return W, H - 6, cut, eng          # -6: bez linijki z opisem na dole


def outline(ksztalt):
    """Obrys breloka (shapely) w układzie pola SVG z brelok_wnuki."""
    from shapely.geometry import Polygon, box
    if ksztalt == 'serce':
        return Polygon(B.heart_pts(38, 34, 60))
    return box(14, 15, 70, 35).buffer(7, quad_segs=32)


def shape_box(ksztalt):
    x0, y0, x1, y1 = outline(ksztalt).bounds
    return x0, y0, x1 - x0, y1 - y0


def heart(cx, cy, w, col):
    pts = B.heart_pts(cx, cy, w)
    return f'<path d="M {" L ".join(f"{x:.3f} {y:.3f}" for x, y in pts)} Z" fill="{col}"/>'


def cell(tytul, imiona, ksztalt):
    """Zwraca (cut_svg, kolor_svg, bialy_svg) dla jednego breloka w jego własnym polu."""
    W, H, cut, eng = parts(tytul, imiona, ksztalt)
    title, names = eng[0], eng[1:]
    hc = None
    if ksztalt == 'tag' and names:
        nums = [float(v) for v in re.findall(r'-?\d+\.?\d*', names[-1])]
        xs, ys_ = nums[0::2], nums[1::2]
        if max(xs) - min(xs) < 4:                      # ostatni element to małe serduszko z brelok_wnuki
            hc = ((max(xs) + min(xs)) / 2, (max(ys_) + min(ys_)) / 2); names = names[:-1]
    col = [f'<path d="{title}" fill="{ROSE}"/>'] + [f'<path d="{d}" fill="{INK}"/>' for d in names]
    # serduszka C/M/Y pod imionami
    if ksztalt == 'serce':
        cx, cy = 38, 48.5
    else:
        cx, cy = hc if hc else (None, None)
    if cx is not None:
        col += [heart(cx + dx, cy, 3.2, c) for dx, c in zip((-4.5, 0, 4.5), DECOR)]
    body = '\n'.join(col)
    white = re.sub(r'fill="#[0-9a-fA-F]{6}"', 'fill="#000"', body)
    return cut, body, white


def sheet(out, ksztalt, orders):
    bx, by, bw, bh = shape_box(ksztalt)
    cols = int((SHEET_W - 2 * MARGIN + GAP) // (bw + GAP))
    rows = int((SHEET_H - 2 * MARGIN + GAP) // (bh + GAP))
    cap = cols * rows
    if len(orders) > cap:
        raise SystemExit(f'Na arkuszu mieści się {cap} szt. ({cols}×{rows}) – podziel zamówienie.')
    ox = (SHEET_W - (cols * bw + (cols - 1) * GAP)) / 2
    oy = (SHEET_H - (rows * bh + (rows - 1) * GAP)) / 2
    cuts, colors, whites, sockets = [], [], [], []
    for i in range(cap):
        r, c = divmod(i, cols)
        tx, ty = ox + c * (bw + GAP) - bx, oy + r * (bh + GAP) - by
        g = f'<g transform="translate({tx:.3f} {ty:.3f})">'
        if i < len(orders):
            t, n = orders[i]
            cut, col, wh = cell(t, n, ksztalt)
            cuts.append(g + '\n'.join(cut) + '</g>')
            colors.append(g + col + '</g>')
            whites.append(g + wh + '</g>')
        # gniazdo w ramce (każde miejsce, także puste) – obrys breloka powiększony o luz 0,3 mm
        poly = outline(ksztalt).buffer(0.3, quad_segs=16)
        d = 'M ' + ' L '.join(f'{x + tx:.3f} {y + ty:.3f}' for x, y in poly.exterior.coords) + ' Z'
        sockets.append(f'<path d="{d}" fill="none" stroke="#ff0000" stroke-width="0.1"/>')
    hdr = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{SHEET_W}mm" height="{SHEET_H}mm" '
           f'viewBox="0 0 {SHEET_W} {SHEET_H}">\n')
    frame = (f'<rect x="0.5" y="0.5" width="{SHEET_W-1}" height="{SHEET_H-1}" fill="none" stroke="#ff0000" stroke-width="0.1"/>'
             f'<path d="M 3 3 L 23 3 L 23 6 L 6 6 L 6 23 L 3 23 Z" fill="none" stroke="#0000ff" stroke-width="0.1"/>')  # narożnik bazowy = grawer
    os.makedirs(out, exist_ok=True)
    base = f'{out}/arkusz-{ksztalt}'
    open(base + '-ciecie.svg', 'w').write(hdr + '<!-- laser: tnij czerwone z płyty 3 mm -->\n' + '\n'.join(cuts) + '\n</svg>\n')
    open(base + '-rama.svg', 'w').write(
        hdr + '<!-- RAMA-SZABLON: płyta 3 mm 290×390, gniazda mają już 0,3 mm luzu, przyłóż ramę do narożnika bazowego stołu drukarki; '
              'niebieski kątownik = grawer orientacyjny (lewy górny róg) -->\n' + frame + '\n'.join(sockets) + '\n</svg>\n')
    open(base + '-kolor.svg', 'w').write(hdr + '\n'.join(colors) + '\n</svg>\n')
    open(base + '-bialy.svg', 'w').write(hdr + '<rect width="100%" height="100%" fill="#fff"/>' + '\n'.join(whites) + '\n</svg>\n')
    pre = hdr + '<rect width="100%" height="100%" fill="#d9b98c"/>' + '\n'.join(
        c.replace('fill="none" stroke="#ff0000"', 'fill="#e8cfa4" stroke="#8a6a3c"') for c in cuts) + '\n'.join(colors) + '\n</svg>\n'
    open(base + '-podglad.svg', 'w').write(pre)
    def png(src, dst, dpi, bg=None):
        cmd = ['rsvg-convert', '-d', str(dpi), '-p', str(dpi), src, '-o', dst] + (['-b', bg] if bg else [])
        subprocess.run(cmd, check=True)
    png(base + '-kolor.svg', base + '-kolor.png', DPI)
    png(base + '-bialy.svg', base + '-bialy.png', DPI)
    png(base + '-podglad.svg', base + '-podglad.png', 100)
    subprocess.run(['rsvg-convert', '-f', 'pdf', base + '-kolor.svg', '-o', base + '-uv.pdf'], check=True)
    for f in ('-kolor.svg', '-bialy.svg', '-podglad.svg'):
        os.remove(base + f)
    # biały: maska w odcieniach szarości bez przezroczystości
    from PIL import Image, ImageFilter
    Image.MAX_IMAGE_PIXELS = None
    # biały ściśnięty o ~0,07 mm (2 px przy 720 dpi), żeby nie wystawał spod koloru
    Image.open(base + '-bialy.png').convert('L').filter(ImageFilter.MaxFilter(5)).save(base + '-bialy.png', dpi=(DPI, DPI))
    im = Image.open(base + '-kolor.png'); im.save(base + '-kolor.png', dpi=(DPI, DPI))
    return cap, len(orders)


if __name__ == '__main__':
    if sys.argv[1] == '--wzory':
        o = sys.argv[2]
        demo = [('Babcia', 'Zosia, Antek, Lena'), ('Dziadek', 'Kuba, Ola'), ('Babcia', 'Maja, Staś, Lena, Kuba'),
                ('Babcia', 'Ola'), ('Dziadek', 'Zosia, Antek, Lena'), ('Babcia', 'Kuba, Ola')]
        for k in ('serce', 'tag'):
            cap, n = sheet(o, k, demo)
            print(k, f'{n} z {cap} miejsc na arkuszu')
    else:
        o, k = sys.argv[1], sys.argv[2]
        orders = [tuple(a.split('|', 1)) for a in sys.argv[3:]]
        print(sheet(o, k, orders))
