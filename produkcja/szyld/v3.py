"""Front v3 (2.12) – wersja łączona: układ jak na wizualizacji Artura (jedna usługa na drzwi,
duże zdjęcie, ukośne pasy CMY), ale po polsku, jasno/kolorowo i z informacją na wejściu.
Podgląd rastrowy (PIL) + naniesienie na zdjęcie frontu. Użycie:
  python3 v3.py <zdjecie_frontu.jpg> <katalog_zdjec_lo> <out_dir>
Wynik: v3-jasna.jpg, v3-kolor.jpg (front) + drzwi-v3-<motyw>.png (płasko)."""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont

FD = '/tmp/teczka/fonts/'
S = 0.6  # px na mm
C_, M_, Y_, K_ = (0, 160, 227), (230, 0, 126), (255, 221, 0), (26, 26, 26)
WH = (255, 255, 255)

def F(n, mm): return ImageFont.truetype(FD + n, max(8, int(mm * S)))
def P(v): return int(v * S)

def cover(img, w, h, fy=0.5):
    im = img.convert('RGB'); r = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = (im.width - w) // 2; y = int((im.height - h) * fy)
    return im.crop((x, y, x + w, y + h))

def stripes(d, w, y0, y1, width_mm=22, order=(C_, M_, Y_)):
    """Ukośne pasy CMY wzdłuż linii od (0,y0) do (w,y1) – y w px."""
    t = P(width_mm)
    for i, col in enumerate(order):
        d.polygon([(0, y0 + i * t), (w, y1 + i * t), (w, y1 + (i + 1) * t), (0, y0 + (i + 1) * t)], fill=col)
    return 3 * t

def pixels(d, x, y, s):
    """Mały znak z kwadracików CMYK (jak w logo)."""
    q = P(s)
    for (dx, dy, col) in [(0, 0, C_), (1.15, -0.2, M_), (2.2, 0.15, Y_), (1.1, 1.0, K_), (0.05, 1.15, Y_), (2.15, 1.2, C_)]:
        d.rounded_rectangle([x + dx * q, y + dy * q, x + dx * q + q * 0.95, y + dy * q + q * 0.95], radius=q * 0.18, fill=col)

def text_fit(d, s, font_name, max_w_mm, max_mm):
    z = max_mm
    while z > 10 and d.textlength(s, font=F(font_name, z)) > P(max_w_mm): z -= 2
    return F(font_name, z), z

def door(w_mm, h_mm, img, theme, col, title, sub, info=False, num=None, fy=0.5):
    if os.environ.get('NOSUB'): sub = []
    W, H = P(w_mm), P(h_mm)
    bg = WH if theme == 'jasna' else col
    fg = K_ if (theme == 'jasna' or col == Y_) else WH
    im = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(im)
    # zdjęcie z ukośną dolną krawędzią
    r0, r1 = (0.50, 0.57) if info else (0.62, 0.69)
    ph0, ph1 = P(h_mm * r0), P(h_mm * r1)
    photo = cover(img, W, ph1 + 4, fy)
    m = Image.new('L', (W, ph1 + 4), 0); ImageDraw.Draw(m).polygon([(0, 0), (W, 0), (W, ph0), (0, ph1)], fill=255)
    im.paste(photo, (0, 0), m)
    st = stripes(d, W, ph1, ph0)
    # ukośny akcent w lewym górnym rogu + piksele
    t = P(14)
    for i, c in enumerate((C_, M_, Y_)):
        d.polygon([(0, P(150) + i * t), (P(150) + i * t, 0), (P(150) + (i + 1) * t, 0), (0, P(150) + (i + 1) * t)], fill=c)
    if num:
        f = F('it-bold.ttf', 70); tw = d.textlength(num, font=f)
        d.rounded_rectangle([W - P(60) - tw - P(40), P(45), W - P(60), P(45) + P(105)], radius=P(14), fill=WH)
        d.text((W - P(60) - P(20) - tw, P(45) + P(18)), num, font=f, fill=K_)
    L = P(60); y = max(ph0, ph1) + st + P(60)
    # etykieta (pasek jak na wizualizacji, ale po polsku)
    for i, line in enumerate(title):
        f, z = text_fit(d, line, 'it-bold.ttf', w_mm - 120, 120 if i == 0 else 85)
        if theme == 'jasna':
            tw = d.textlength(line, font=f)
            d.rectangle([0, y - P(14), L + tw + P(30), y + P(z * 0.78) + P(16)], fill=K_)
            d.text((L, y - P(z * 0.2)), line, font=f, fill=WH)
        else:
            d.text((L, y - P(z * 0.2)), line, font=f, fill=fg)
        y += P(z * 0.78) + P(34)
    y += P(20)
    for s in sub:
        f = F('it-reg.ttf', 62)
        d.ellipse([L, y + P(20), L + P(22), y + P(42)], fill=col if theme == 'jasna' else fg)
        d.text((L + P(45), y), s, font=f, fill=fg); y += P(80)
    if info:
        # pasek informacyjny na dole wejścia
        bh = P(330); y0 = H - bh - P(40)
        box = Y_ if theme == 'jasna' else WH
        d.rectangle([0, y0, W, y0 + bh], fill=box)
        d.text((L, y0 + P(35)), 'pn–pt 9:00–15:00', font=F('it-bold.ttf', 80), fill=K_)
        d.text((L, y0 + P(140)), 'lub po uzgodnieniu – zadzwoń:', font=F('it-reg.ttf', 54), fill=K_)
        d.text((L, y0 + P(215)), '609 040 274', font=F('it-bold.ttf', 90), fill=K_)
    else:
        f = F('it-semi.ttf', 64); s = 'aiprints.pl'
        d.text((L, H - P(140)), s, font=f, fill=fg)
        if theme != 'jasna': d.rounded_rectangle([W - P(250), H - P(190), W - P(50), H - P(40)], radius=P(20), fill=WH)
        pixels(d, W - P(220), H - P(160), 42)
    return im

def coeffs(dst, src):
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; B += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()

def place(base, flat, quad):
    w, h = flat.size; src = [(0, 0), (w, 0), (w, h), (0, h)]
    k = coeffs(quad, src)
    fl = flat.convert('RGBA'); fl.putalpha(255)
    warped = fl.transform(base.size, Image.PERSPECTIVE, k, Image.BICUBIC)
    base.paste(warped, (0, 0), warped)

# szyby na zdjęciu frontu (1195×896): TL, TR, BR, BL
Q = {'L': [(209, 406), (345, 411), (342.5, 697.5), (204, 715)],
     'M': [(604, 432.5), (691.5, 434), (692.5, 655), (605, 660)],
     'R': [(804, 447.5), (850, 449), (852.5, 631), (806, 635)]}

FY = float(os.environ.get('FY', '0.5'))

if __name__ == '__main__':
    front, imgd, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    o = lambda f: Image.open(os.path.join(imgd, f))
    for theme in ('jasna', 'kolor'):
        dl = door(820, 1850, o('drzwi_fineart.jpg'), theme, Y_, ['FINE ART', 'I ODBITKI ZDJĘĆ'],
                  ['druk pigmentowy giclée', 'papiery Hahnemühle'], info=True, num='98B', fy=FY)
        dm = door(850, 1850, o('drzwi_k9.jpg'), theme, M_, ['PREZENTY', 'I GRAWER'],
                  ['kryształy 3D ze zdjęciem', 'grawer na łupku i metalu'], fy=FY)
        dr = door(850, 1850, o('drzwi_firmy.jpg'), theme, C_, ['DLA FIRM'],
                  ['tabliczki i tablice', 'statuetki i nagrody', 'ulotki, katalogi, naklejki'], fy=FY)
        sheet = Image.new('RGB', (dl.width + dm.width + dr.width + P(160), dl.height + P(80)), (225, 225, 225))
        x = P(40)
        for im in (dl, dm, dr): sheet.paste(im, (x, P(40))); x += im.width + P(40)
        sheet.save(os.path.join(out, f'drzwi-v3-{theme}.png'))
        base = Image.open(front).convert('RGB')
        for k, im in (('L', dl), ('M', dm), ('R', dr)): place(base, im, Q[k])
        base.save(os.path.join(out, f'v3-{theme}.jpg'), quality=92)
