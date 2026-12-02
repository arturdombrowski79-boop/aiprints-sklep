"""Tablica na ścianę: przezroczysta płyta 5 mm na 4 dystansach + litery 3 mm (czarne) i kwadraty logo (C/M/Y/K).
Podgląd 3 wariantów czcionek na zdjęciu od Artura. Użycie: python3 tablica.py <zdjecie> <logo.png> <out_dir>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FD = '/tmp/tab/fonts/'; TF = '/tmp/teczka/fonts/'
BOX = (277, 187, 1038, 758)            # tablica 160×120 cm na zdjęciu (px, ~4,76 px/cm)
C_, M_, Y_, K_ = (0, 160, 227), (230, 0, 126), (255, 214, 0), (24, 24, 24)

def vf(name, size, wght):
    f = ImageFont.truetype(name, size)
    try: f.set_variation_by_axes([wght])
    except Exception: pass
    return f

def clean_wall(base):
    """Zamaluj starą tablicę fakturą ściany z lewej strony."""
    x0, y0, x1, y1 = BOX
    patch = base.crop((170, y0 - 5, 262, y1 + 5))
    out = base.copy(); x = x0 - 8; flip = False
    while x < x1 + 8:
        p = patch.transpose(Image.FLIP_LEFT_RIGHT) if flip else patch
        out.paste(p, (x, y0 - 5)); x += p.width; flip = not flip
    return out

def layer(w, h):
    return Image.new('RGBA', (w, h), (0, 0, 0, 0))

def text_c(d, cx, y, s, f, fill, track=0):
    if not track:
        tw = d.textlength(s, font=f); d.text((cx - tw / 2, y), s, font=f, fill=fill); return
    ws = [d.textlength(ch, font=f) for ch in s]; tw = sum(ws) + track * (len(s) - 1); x = cx - tw / 2
    for ch, w in zip(s, ws): d.text((x, y), ch, font=f, fill=fill); x += w + track

def render(base, logo, variant):
    x0, y0, x1, y1 = BOX; W, H = x1 - x0, y1 - y0
    im = clean_wall(base).convert('RGBA')
    # płyta: lekki połysk + krawędź
    pl = layer(W, H); d = ImageDraw.Draw(pl)
    d.rectangle([0, 0, W - 1, H - 1], fill=(255, 255, 255, 26), outline=(255, 255, 255, 170), width=2)
    d.line([(3, H - 3), (W - 3, H - 3)], fill=(150, 150, 150, 90), width=2)
    for i in range(0, W, 3): d.line([(i, 0), (i - 120, H)], fill=(255, 255, 255, 3))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([4, 6, W + 2, H + 4], outline=(0, 0, 0, 40), width=3)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)), (x0, y0)); im.alpha_composite(pl, (x0, y0))
    # litery na osobnej warstwie -> cień (odstają 3 mm + płyta na dystansach)
    L = layer(W, H); d = ImageDraw.Draw(L); cx = W / 2
    U = W * 0.74; OY = (H - U) / 2
    lw = int(W * (0.78 if variant != 'C' else 0.76)); lg = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    ly = int(OY + U * (0.13 if variant != 'B' else 0.10)); L.alpha_composite(lg, (int(cx - lw / 2), ly)); yb = ly + lg.height
    if variant == 'A':      # Outfit – nowoczesny, szeroki odstęp
        f = vf(FD + 'Outfit%5Bwght%5D.ttf', int(U * 0.085), 500)
        text_c(d, cx, yb + U * 0.06, 'PREZENTY · DRUK', f, K_ + (255,), track=int(U * 0.018))
        text_c(d, cx, yb + U * 0.06 + U * 0.12, 'GRAWER · FINE ART', f, K_ + (255,), track=int(U * 0.018))
        bw = W * 0.18; by = yb + U * 0.06 + U * 0.26
        for i, c in enumerate((C_, M_, Y_)): d.rectangle([cx - 1.5 * bw + i * bw, by, cx - 1.5 * bw + (i + 1) * bw - 4, by + U * 0.018], fill=c + (255,))
    elif variant == 'B':    # Instrument Serif italic – elegancki
        f = ImageFont.truetype(TF + 'is.ttf', int(U * 0.13))
        text_c(d, cx, yb + U * 0.03, 'pracownia druku', f, K_ + (255,))
        text_c(d, cx, yb + U * 0.03 + U * 0.13, 'i personalizacji', f, K_ + (255,))
        f2 = vf(FD + 'Outfit%5Bwght%5D.ttf', int(U * 0.05), 500)
        text_c(d, cx, yb + U * 0.36, 'PREZENTY · GRAWER · FINE ART · DRUK 3D', f2, K_ + (255,), track=int(U * 0.008))
    else:                   # Unbounded – mocny, z kwadratami C/M/Y jako separatory
        f = vf(FD + 'Unbounded%5Bwght%5D.ttf', int(U * 0.056), 600)
        words = ['DRUK', 'GRAWER', '3D', 'FINE ART']; cols = [C_, M_, Y_]
        sq = U * 0.03; gap = U * 0.035
        ws = [d.textlength(w, font=f) for w in words]; tw = sum(ws) + (len(words) - 1) * (sq + 2 * gap)
        x = cx - tw / 2; y = yb + U * 0.08
        for i, (w, ww) in enumerate(zip(words, ws)):
            d.text((x, y), w, font=f, fill=K_ + (255,)); x += ww
            if i < len(words) - 1:
                d.rectangle([x + gap, y + U * 0.025, x + gap + sq, y + U * 0.025 + sq], fill=cols[i] + (255,)); x += sq + 2 * gap
        f2 = vf(FD + 'Unbounded%5Bwght%5D.ttf', int(U * 0.04), 400)
        text_c(d, cx, y + U * 0.15, 'PRACOWNIA  ·  CHORZÓW', f2, K_ + (255,), track=int(U * 0.012))
    a = L.split()[3]
    shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); shadow.putalpha(a.point(lambda v: v * 0.45))
    shadow = shadow.filter(ImageFilter.GaussianBlur(3))
    im.alpha_composite(shadow, (x0 + 5, y0 + 7)); im.alpha_composite(L, (x0, y0))
    # dystanse
    D = ImageDraw.Draw(im); r = 13
    for (px, py) in [(x0 + 27, y0 + 27), (x1 - 27, y0 + 27), (x0 + 27, y1 - 27), (x1 - 27, y1 - 27)]:
        D.ellipse([px - r + 3, py - r + 4, px + r + 3, py + r + 4], fill=(0, 0, 0, 60))
        D.ellipse([px - r, py - r, px + r, py + r], fill=(196, 198, 202), outline=(120, 122, 126), width=2)
        D.ellipse([px - 6, py - 7, px + 2, py - 1], fill=(240, 240, 242))
    return im.convert('RGB')

if __name__ == '__main__':
    src, logo_p, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
    base = Image.open(src).convert('RGB'); logo = Image.open(logo_p).convert('RGBA')
    for v in 'ABC': render(base, logo, v).save(os.path.join(out, f'tablica-{v}.jpg'), quality=92)
