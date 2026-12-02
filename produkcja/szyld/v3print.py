"""Front v3d (kolor) – pliki do druku drzwi na HP Latex (folia OWV), 1:1, spad 20 mm, CMYK, zdjęcia ~250 dpi.
Geometria jak w v3.py (podgląd). Użycie:
  python3 v3print.py <katalog_zdjec> <out_dir> [lewe srodek prawe]
Zdjęcia w katalogu: v3_fineart.*, v3_krysztal.*, v3_firmy.* (RGB, dowolny rozmiar).
Tekst zostaje fontem – potem gs -dNoOutputFonts (krzywe)."""
import sys, os
from PIL import Image, ImageCms
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

FD = '/tmp/teczka/fonts/'
for n, f in (('IT', 'it-reg.ttf'), ('ITs', 'it-semi.ttf'), ('ITb', 'it-bold.ttf')):
    pdfmetrics.registerFont(TTFont(n, FD + 'rl-' + f))
B = 20; DPI = 250
C_, M_, Y_, K_, WH = (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1), (0, 0, 0, 0)
FOGRA = '/usr/share/texlive/texmf-dist/tex/generic/colorprofiles/FOGRA39L_coated.icc'
Image.MAX_IMAGE_PIXELS = None

def find(d, stem):
    for e in ('png', 'jpg', 'jpeg', 'tif'):
        p = os.path.join(d, f'{stem}.{e}')
        if os.path.exists(p): return p
    raise SystemExit(f'brak zdjęcia {stem} w {d}')

def prep(src, wmm, hmm, fy, out):
    """Kadr cover do wmm×hmm, skala do DPI (bez powiększania ponad 1,15× źródła), CMYK FOGRA39."""
    im = Image.open(src).convert('RGB')
    tw, th = round(wmm / 25.4 * DPI), round(hmm / 25.4 * DPI)
    r = max(tw / im.width, th / im.height)
    cw, ch = tw / r, th / r
    x0 = (im.width - cw) / 2; y0 = (im.height - ch) * fy
    im = im.crop((round(x0), round(y0), round(x0 + cw), round(y0 + ch)))
    if r < 1.15: im = im.resize((tw, th), Image.LANCZOS)          # docelowe 250 dpi
    else: im = im.resize((round(cw * 1.15), round(ch * 1.15)), Image.LANCZOS)  # nie dmuchać za bardzo
    srgb = ImageCms.createProfile('sRGB')
    im = ImageCms.profileToProfile(im, srgb, ImageCms.getOpenProfile(FOGRA), outputMode='CMYK',
                                   renderingIntent=ImageCms.Intent.PERCEPTUAL)
    im.save(out, 'JPEG', quality=93, dpi=(DPI, DPI))
    eff = im.width / (wmm / 25.4)
    print(f'  zdjęcie {os.path.basename(src)} → {im.width}×{im.height} px, efektywnie {eff:.0f} dpi')
    return out

def fit(s, font, maxw, maxz):
    z = maxz
    while z > 10 and pdfmetrics.stringWidth(s, font, z * mm) > maxw * mm: z -= 1
    return z

def qrbox(c, x, y, size, url, cap, P=None):
    """Biała ramka z kodem QR (czarne moduły, wektor) i podpisem pod kodem. x,y = lewy dolny róg ramki [mm]."""
    import segno
    q = segno.make(url, error='m', boost_error=False); n = q.symbol_size(border=0)[0]
    pad = size * 0.09; capz = size * 0.11; bh = size + capz * 1.5
    c.setFillColorCMYK(*WH); c.roundRect(x * mm, y * mm, size * mm, bh * mm, size * 0.08 * mm, fill=1, stroke=0)
    m = (size - 2 * pad) / n; top = y + bh - pad
    c.setFillColorCMYK(*K_)
    for r, row in enumerate(q.matrix):
        for k, v in enumerate(row):
            if v: c.rect((x + pad + k * m) * mm, (top - (r + 1) * m) * mm, m * mm + 0.05, m * mm + 0.05, fill=1, stroke=0)
    z = fit(cap, 'ITb', size - 2 * pad, capz)
    c.setFont('ITb', z * mm); tw = pdfmetrics.stringWidth(cap, 'ITb', z * mm) / mm
    c.drawString((x + (size - tw) / 2) * mm, (y + pad * 0.75) * mm, cap)
    return bh

def door(out, w, h, img, col, title, info=False, num=None, fy=0.5, tmpd='/tmp', qr=None):
    fg = K_ if col == Y_ else WH
    c = canvas.Canvas(out, pagesize=((w + 2 * B) * mm, (h + 2 * B) * mm))
    c.translate(B * mm, B * mm)
    P = lambda x, y: (x * mm, (h - y) * mm)                  # współrzędne od lewego górnego rogu formatu netto
    def poly(pts, fill):
        p = c.beginPath(); p.moveTo(*P(*pts[0]))
        for q in pts[1:]: p.lineTo(*P(*q))
        p.close(); c.setFillColorCMYK(*fill); c.drawPath(p, fill=1, stroke=0)
    c.setFillColorCMYK(*col); c.rect(-B * mm, -B * mm, (w + 2 * B) * mm, (h + 2 * B) * mm, fill=1, stroke=0)
    r0, r1 = (0.50, 0.57) if info else (0.62, 0.69)
    ph0, ph1 = h * r0, h * r1
    k = (ph0 - ph1) / w                                       # nachylenie linii (spada w lewo)
    yl = lambda x: ph1 + k * x
    # zdjęcie przycięte ukośnie
    jpg = prep(img, w + 2 * B, ph1 + B - k * B + 2, fy, os.path.join(tmpd, os.path.basename(out) + '.jpg'))
    c.saveState()
    p = c.beginPath(); p.moveTo(*P(-B, -B)); p.lineTo(*P(w + B, -B)); p.lineTo(*P(w + B, yl(w + B))); p.lineTo(*P(-B, yl(-B))); p.close()
    c.clipPath(p, stroke=0, fill=0)
    ih = ph1 + B - k * B + 2
    c.drawImage(jpg, -B * mm, (h - (ih - B)) * mm, (w + 2 * B) * mm, ih * mm)
    c.restoreState()
    # pasy C/M/Y wzdłuż linii (do spadu)
    t = 22
    for i, cc in enumerate((C_, M_, Y_)):
        poly([(-B, yl(-B) + i * t), (w + B, yl(w + B) + i * t), (w + B, yl(w + B) + (i + 1) * t), (-B, yl(-B) + (i + 1) * t)], cc)
    # akcent w lewym górnym rogu (do spadu)
    a = 14
    for i, cc in enumerate((C_, M_, Y_)):
        poly([(-B, 150 + B + i * a), (150 + B + i * a, -B), (150 + B + (i + 1) * a, -B), (-B, 150 + B + (i + 1) * a)], cc)
    if num:
        z = 70; tw = pdfmetrics.stringWidth(num, 'ITb', z * mm) / mm
        x1 = w - 60; x0 = x1 - tw - 40
        c.setFillColorCMYK(*WH); c.roundRect(x0 * mm, (h - 150) * mm, (x1 - x0) * mm, 105 * mm, 14 * mm, fill=1, stroke=0)
        c.setFillColorCMYK(*K_); c.setFont('ITb', z * mm); c.drawString((x1 - 20 - tw) * mm, (h - (45 + 18 + 0.969 * z)) * mm, num)
    L = 60; y = max(ph0, ph1) + 3 * t + 60
    c.setFillColorCMYK(*fg)
    for i, line in enumerate(title):
        z = fit(line, 'ITb', w - 120, 120 if i == 0 else 85)
        c.setFont('ITb', z * mm); c.drawString(L * mm, (h - (y + 0.769 * z)) * mm, line)
        y += 0.78 * z + 34
    if info:
        bh = 330; y0 = h - bh - 40
        c.setFillColorCMYK(*WH); c.rect(-B * mm, (h - y0 - bh) * mm, (w + 2 * B) * mm, bh * mm, fill=1, stroke=0)
        c.setFillColorCMYK(*K_)
        for s, f, z, yy in (('pn–pt 9:00–15:00', 'ITb', 80, 35), ('lub po uzgodnieniu – zadzwoń:', 'IT', 54, 140), ('609 040 274', 'ITb', 90, 215)):
            c.setFont(f, z * mm); c.drawString(L * mm, (h - (y0 + yy + 0.969 * z)) * mm, s)
        c.setFillColorCMYK(*Y_); c.rect(-B * mm, -B * mm, (w + 2 * B) * mm, (B + 40) * mm, fill=1, stroke=0)
    else:
        c.setFillColorCMYK(*fg); c.setFont('ITs', 64 * mm); c.drawString(L * mm, (h - (h - 140 + 0.969 * 64)) * mm, 'aiprints.pl')
        if qr:
            url, cap = qr; size = 200
            qrbox(c, w - 50 - size, 35, size, url, cap)
    c.showPage(); c.save()

if __name__ == '__main__':
    imgd, outd = sys.argv[1:3]; which = sys.argv[3:] or ['lewe', 'srodek', 'prawe']
    os.makedirs(outd, exist_ok=True); tmpd = os.path.join(outd, '_tmp'); os.makedirs(tmpd, exist_ok=True)
    jobs = {
        'lewe': ('Drzwi lewe (wejscie) 82x185 v3d', 820, find(imgd, 'v3_fineart'), Y_, ['FINE ART', 'I ODBITKI ZDJĘĆ'], dict(info=True, num='98B', fy=0.5)),
        'srodek': ('Drzwi srodkowe 85x185 v3d', 850, find(imgd, 'v3_krysztal'), M_, ['PREZENTY', 'I GRAWER'], dict(fy=0.45, qr=('https://aiprints.pl/sklep?utm_source=witryna&utm_medium=qr&utm_campaign=drzwi-prezenty', 'SKLEP ONLINE'))),
        'prawe': ('Drzwi prawe 85x185 v3d', 850, find(imgd, 'v3_firmy'), C_, ['DLA FIRM'], dict(fy=0.5, qr=('https://aiprints.pl/dla-firm?utm_source=witryna&utm_medium=qr&utm_campaign=drzwi-firmy', 'OFERTA DLA FIRM'))),
    }
    for k in which:
        name, w, img, col, title, kw = jobs[k]
        out = os.path.join(outd, name + ' - surowy.pdf'); print(name)
        door(out, w, 1850, img, col, title, tmpd=tmpd, **kw)
