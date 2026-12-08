# Rolka/relacja 9:16 „Montaż filmu z Twoich nagrań” – animacja z kodu (PIL → ffmpeg).
# Prawdziwe kadry z filmów Artura (miniatury i podglądy) + grafika. python3 reel.py out.mp4 [--sheet sheet.jpg]
import sys, os, math, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
W, H, FPS, DUR = 1080, 1920, 30, 29.5
FD = HERE + '/fonts/InterDisplay-'
SER = HERE + '/../prez-lokale/fonts/display.ttf'
_fc = {}
def F(w, s):
    k = (w, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(SER if w == 'ser' else FD + w + '.otf', s)
    return _fc[k]
INK = (20, 18, 16); ACC = (232, 93, 36); PAPER = (247, 243, 236); C = (0, 174, 239); M = (236, 0, 140); Y = (255, 221, 0)
PRICE = os.environ.get('CENA', '499 zł')  # cena „od” (film 10 min, decyzja Artura 8.12)
def ease(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)
def eo(x): x = max(0., min(1., x)); return 1 - (1 - x) ** 3
def back(x):
    x = max(0., min(1., x)); c1 = 1.70158; c3 = c1 + 1; return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def ld(n): return Image.open(f'{HERE}/assets/c_{n}.jpg').convert('RGB')
IM = {n: ld(n) for n in ['dubaj', 'burano', 'zator', 'park', 'wenecja', 'grimaud', 'tropez_dron', 'tropez_noc', 'tropez_pip', 'grimaud_pip', 'jacht']}
LOGO = Image.open(HERE + '/assets/logo-white.png').convert('RGBA'); LOGO = LOGO.crop(LOGO.getbbox())

def cover(im, w, h, z=1.0, ox=.5, oy=.5):
    s = max(w / im.width, h / im.height) * z; r = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    x = int((r.width - w) * ox); y = int((r.height - h) * oy); return r.crop((x, y, x + w, y + h))
def rmask(w, h, r):
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); return m
def paste_card(base, im, x, y, w, h, r=28, shadow=True, alpha=1.0, rot=0, border=None):
    w, h = int(w), int(h)
    if w < 4 or h < 4: return
    r = min(r, w // 2, h // 2)
    card = Image.new('RGBA', (w, h)); card.paste(im.resize((w, h)) if im.size != (w, h) else im, (0, 0)); card.putalpha(rmask(w, h, r))
    if border:
        d = ImageDraw.Draw(card); d.rounded_rectangle((0, 0, w - 1, h - 1), r, outline=border, width=6)
    if rot: card = card.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1: a = card.getchannel('A').point(lambda v: int(v * alpha)); card.putalpha(a)
    cx, cy = int(x + w / 2 - card.width / 2), int(y + h / 2 - card.height / 2)
    if shadow:
        sh = Image.new('RGBA', card.size, (0, 0, 0, 0)); sh.putalpha(card.getchannel('A').point(lambda v: int(v * .55)))
        sh = sh.filter(ImageFilter.GaussianBlur(22)); base.alpha_composite(sh, (cx + 10, cy + 24))
    base.alpha_composite(card, (cx, cy))
def text(d, xy, s, f, fill=(255, 255, 255), anchor='la', sh=True):
    if sh: d.text((xy[0] + 3, xy[1] + 4), s, font=f, fill=(0, 0, 0, 120), anchor=anchor)
    d.text(xy, s, font=f, fill=fill, anchor=anchor)
def headline(base, lines, t, y, size=104, t0=0.):
    """linie [(tekst, kolor)] – wjazd słowo po słowie od dołu"""
    d = ImageDraw.Draw(base); f = F('Black', size)
    for i, (s, col) in enumerate(lines):
        k = eo((t - t0 - i * .18) / .45)
        if k <= 0: continue
        layer = Image.new('RGBA', (W, size + 60)); dl = ImageDraw.Draw(layer)
        text(dl, (W // 2, 10), s, f, col + (255,) if len(col) == 3 else col, anchor='ma')
        layer.putalpha(layer.getchannel('A').point(lambda v: int(v * k)))
        base.alpha_composite(layer, (0, int(y + i * (size * 1.08) + (1 - k) * 70)))
def chip(base, cx, cy, s, k, bg=(255, 255, 255), fg=INK, size=50):
    if k <= 0: return
    f = F('SemiBold', size); tw = f.getlength(s); w, h = int(tw + size * 1.4), int(size * 1.9)
    c = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(c); d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=bg + (255,)); d.text((w / 2, h / 2), s, font=f, fill=fg, anchor='mm')
    sc = back(k); c = c.resize((max(1, int(w * sc)), max(1, int(h * sc))))
    c.putalpha(c.getchannel('A').point(lambda v: int(v * min(1, k * 2))))
    base.alpha_composite(c, (int(cx - c.width / 2), int(cy - c.height / 2)))

def bg(t, hue=0):
    g = np.zeros((H, W, 3), np.float32); yy = np.linspace(0, 1, H)[:, None]; xx = np.linspace(0, 1, W)[None, :]
    g[...] = np.array(INK, np.float32)
    cx, cy = .5 + .25 * math.sin(t * .4 + hue), .3 + .1 * math.cos(t * .3)
    glow = np.exp(-(((xx - cx) * 1.2) ** 2 + ((yy - cy) * .8) ** 2) / .08)[..., None]
    col = np.array([ACC, (40, 60, 120), (110, 30, 80)][hue % 3], np.float32)
    g = g + glow * (col - g) * .35
    return Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert('RGBA')
_bgc = {}
def BG(t, hue):
    k = (round(t * 6) / 6, hue)
    if k not in _bgc:
        if len(_bgc) > 8: _bgc.clear()
        _bgc[k] = bg(k[0], hue)
    return _bgc[k].copy()

# ——— sceny ———
TILES = ['dubaj', 'burano', 'grimaud', 'zator', 'wenecja', 'park', 'tropez_dron', 'jacht', 'tropez_noc', 'dubaj', 'burano', 'grimaud']
NAMES = ['IMG_4821.MOV', 'GOPR0173.MP4', 'DJI_0042.MP4', 'IMG_0912.MOV', 'VID_2019.MP4', 'IMG_7730.MOV', 'DJI_0118.MP4', 'IMG_5150.MOV', 'C0034.MP4', 'IMG_2201.MOV', 'GOPR0411.MP4', 'IMG_8812.MOV']
YEARS = ['2019', '2023', '2022', '2021', '2019', '2024', '2022', '2023', '2022', '2020', '2023', '2021']
def tile_pos(i, t):
    c, r = i % 3, i // 3; return 60 + c * 330, 700 + r * 290 - t * 22
def s1(t):  # 0–5: nagrania leżą latami
    b = BG(t, 0); d = ImageDraw.Draw(b)
    for i, n in enumerate(TILES):
        k = eo((t - .1 - i * .05) / .5)
        if k <= 0: continue
        x, y = tile_pos(i, t); im = ImageEnhance.Color(cover(IM[n], 300, 250)).enhance(.25); im = ImageEnhance.Brightness(im).enhance(.75)
        paste_card(b, im, x, y + (1 - k) * 120, 300, 250, 22, alpha=k)
        dd = ImageDraw.Draw(b); dd.text((x + 16, y + 200 + (1 - k) * 120), NAMES[i] + ' · ' + YEARS[i], font=F('Medium', 24), fill=(255, 255, 255, int(220 * k)))
    headline(b, [('Nagrania z wakacji', (255, 255, 255)), ('leżą od lat?', ACC)], t, 210, 104, .3)
    # pasek pamięci telefonu
    k = eo((t - 1.6) / .5)
    if k > 0:
        d = ImageDraw.Draw(b); x0, y0 = 140, 1830 - int(30 * (1 - k)); pul = .6 + .4 * math.sin(t * 7)
        d.rounded_rectangle((x0 - 30, y0 - 70, W - x0 + 30, y0 + 50), 30, fill=(255, 255, 255, int(235 * k)))
        d.text((x0, y0 - 52), 'Pamięć telefonu', font=F('SemiBold', 30), fill=INK); d.text((W - x0, y0 - 52), '98% zajęte', font=F('Bold', 30), fill=(210, 40, 40), anchor='ra')
        d.rounded_rectangle((x0, y0, W - x0, y0 + 22), 11, fill=(225, 225, 225)); d.rounded_rectangle((x0, y0, x0 + int((W - 2 * x0) * .98 * eo((t - 1.6) / 1.2)), y0 + 22), 11, fill=(int(210 * pul + 40), 40, 40))
    return b
def s2(t):  # 5–9.5: przyślij
    b = BG(t + 5, 0); cx, cy = W // 2, 1080
    k0 = eo(t / .9)
    for i, n in enumerate(TILES):
        x, y = tile_pos(i, 5 + t); kk = ease((t - i * .05) / .9)
        tx, ty = x + (cx - 150 - x) * kk, y + (cy - 125 - y) * kk; sc = 1 - .75 * kk
        if kk >= .98: continue
        im = cover(IM[n], 300, 250); im = ImageEnhance.Color(im).enhance(.25 + .75 * kk)
        paste_card(b, im, tx + 150 * (1 - sc), ty + 125 * (1 - sc), int(300 * sc), int(250 * sc), 22, alpha=1 - kk * .6, rot=(i - 5) * 4 * kk)
    # krąg z strzałką
    k = back((t - .7) / .6)
    if k > 0:
        d = ImageDraw.Draw(b); r = int(170 * k); pul = 1 + .04 * math.sin(t * 6)
        d.ellipse((cx - r * pul, cy - r * pul, cx + r * pul, cy + r * pul), fill=ACC)
        a = F('Black', max(4, int(170 * k))); d.text((cx, cy + 6), '↓', font=a, fill=(255, 255, 255), anchor='mm')
    headline(b, [('Przyślij je', (255, 255, 255)), ('do nas', ACC)], t, 260, 112, .2)
    for i, s in enumerate(['telefon', 'aparat', 'kamera sportowa', 'dron', 'stara kamera']):
        chip(b, [270, 800, 350, 800, 540][i], [1420, 1420, 1560, 1560, 1700][i], s, eo((t - 1.4 - i * .15) / .4))
    k = eo((t - 2.6) / .5)
    if k > 0:
        d = ImageDraw.Draw(b); d.text((W // 2, 1790), 'link  ·  pendrive  ·  dysk w pracowni', font=F('Medium', 38), fill=(255, 255, 255, int(200 * k)), anchor='ma')
    return b
ROUTE = [(840, 790, 'Chorzów'), (640, 1080, 'Wiedeń'), (330, 1500, 'Wenecja'), (430, 1400, 'Burano')]
def s3(t):  # 9.5–14.5: mapa z GPS
    b = BG(t + 9.5, 1); d = ImageDraw.Draw(b)
    # panel mapy
    k = eo(t / .5); x0, y0, x1, y1 = 60, 640, W - 60, 1760
    pan = Image.new('RGBA', (x1 - x0, y1 - y0), (18, 32, 52, int(250 * k))); dp = ImageDraw.Draw(pan)
    for gx in range(0, pan.width, 90): dp.line((gx, 0, gx, pan.height), fill=(60, 90, 130, 70), width=2)
    for gy in range(0, pan.height, 90): dp.line((0, gy, pan.width, gy), fill=(60, 90, 130, 70), width=2)
    # stylizowane wybrzeże Adriatyku
    coast = [(60, 1560), (200, 1530), (330, 1540), (430, 1470), (560, 1560), (700, 1700), (760, 1760)]
    dp.polygon([(x - x0, y - y0) for x, y in coast] + [(60 - x0, y1 - y0)], fill=(30, 70, 120, int(220 * k)))
    pan.putalpha(Image.composite(pan.getchannel('A'), Image.new('L', pan.size, 0), rmask(pan.width, pan.height, 40)))
    b.alpha_composite(pan, (x0, y0)); d = ImageDraw.Draw(b)
    # trasa
    pr = ease((t - .8) / 2.6); pts = ROUTE; seg = len(pts) - 1; L = pr * seg
    for i in range(seg):
        if L <= i: break
        a, c = pts[i], pts[i + 1]; f = min(1, L - i); ex, ey = a[0] + (c[0] - a[0]) * f, a[1] + (c[1] - a[1]) * f
        n = int(math.hypot(ex - a[0], ey - a[1]) / 22)
        for j in range(n + 1):
            px, py = a[0] + (ex - a[0]) * j / max(n, 1), a[1] + (ey - a[1]) * j / max(n, 1); d.ellipse((px - 7, py - 7, px + 7, py + 7), fill=ACC)
    for i, (px, py, nm) in enumerate(pts):
        kk = back((L - i + .15) / .4) if i else back((t - .6) / .4)
        if kk <= 0: continue
        r = 22 * kk; d.ellipse((px - r - 8, py - r - 8, px + r + 8, py + r + 8), fill=(255, 255, 255)); d.ellipse((px - r, py - r, px + r, py + r), fill=ACC)
        L_ = nm in ('Wenecja', 'Chorzów'); text(d, (px - 40, py + (10 if nm == 'Wenecja' else -60)) if L_ else (px + 40, py - 26), nm, F('Bold', 44), anchor='ra' if L_ else 'la')
    # zdjęcia z GPS przypięte do miejsc
    for i, (n, px, py, rot, tt) in enumerate([('wenecja', 0, 0, -6, 2.6), ('burano', 0, 0, 5, 3.2)]):
        kk = back((t - tt) / .5)
        if kk <= 0: continue
        w, h = int(250 * kk), int(330 * kk); im = cover(IM[n], 250, 330)
        pol = Image.new('RGB', (270, 380), (255, 255, 255)); pol.paste(im, (10, 10)); ImageDraw.Draw(pol).text((135, 352), ['45.437° N  12.333° E', '45.485° N  12.417° E'][i], font=F('Medium', 18), fill=INK, anchor='mm')
        paste_card(b, pol, [700, 160][i] + 135 * (1 - kk), [1220, 860][i] + 190 * (1 - kk), int(270 * kk), int(380 * kk), 6, rot=rot)
    headline(b, [('Masz zdjęcia?', (255, 255, 255)), ('Z ich GPS zrobimy', (255, 255, 255)), ('mapę Twojej trasy', ACC)], t, 170, 92, .2)
    return b
TRACKS = [('WIDEO', ['tropez_dron', 'wenecja', 'burano', 'dubaj', 'grimaud']), ('ZDJĘCIA', ['jacht', 'tropez_noc', 'park']), ('MUZYKA', None), ('NAPISY', None)]
def s4(t):  # 14.5–20: montaż na farmie AI
    b = BG(t + 14.5, 2); d = ImageDraw.Draw(b)
    x0, y0, x1 = 60, 700, W - 60
    k = eo(t / .4); d.rounded_rectangle((x0, y0, x1, y0 + 640), 36, fill=(32, 30, 28, int(255 * k)))
    tl0 = x0 + 190; tw = x1 - 30 - tl0
    for r, (nm, clips) in enumerate(TRACKS):
        ty = y0 + 50 + r * 140; d.text((x0 + 30, ty + 40), nm, font=F('Bold', 26), fill=(190, 185, 175, int(255 * k)))
        d.rounded_rectangle((tl0, ty, x1 - 30, ty + 110), 14, fill=(48, 45, 42, int(255 * k)))
        if clips:
            cw = tw / len(clips)
            for j, n in enumerate(clips):
                kk = eo((t - .3 - j * .22 - r * .4) / .45)
                if kk <= 0: continue
                cx = tl0 + j * cw + (1 - kk) * 500
                paste_card(b, cover(IM[n], int(cw - 8), 106), cx + 4, ty + 2, int(cw - 8), 106, 10, shadow=False, alpha=kk)
        elif nm == 'MUZYKA':
            kk = eo((t - 1.2) / .8); n = int(120 * kk)
            for j in range(n):
                xx = tl0 + 10 + j * (tw - 20) / 120; a = 12 + 38 * abs(math.sin(j * .7) * math.sin(j * .13 + 1))
                d.line((xx, ty + 55 - a, xx, ty + 55 + a), fill=(120, 200, 150), width=4)
        else:
            for j, s in enumerate(['Wenecja · 7 kwietnia', 'Burano', 'Powrót']):
                kk = eo((t - 1.6 - j * .25) / .4)
                if kk <= 0: continue
                xx = tl0 + 10 + j * tw / 3; d.rounded_rectangle((xx, ty + 25, xx + tw / 3 - 20, ty + 85), 10, fill=(90, 70, 160)); d.text((xx + 14, ty + 40), s, font=F('SemiBold', 24), fill=(255, 255, 255))
    ph = tl0 + tw * ease((t - .5) / 4.6); d.line((ph, y0 + 30, ph, y0 + 610), fill=ACC, width=5); d.polygon([(ph - 14, y0 + 22), (ph + 14, y0 + 22), (ph, y0 + 42)], fill=ACC)
    # lista + render
    for i, s in enumerate(['najlepsze ujęcia', 'kolory i jasność', 'muzyka i napisy', 'mapa trasy']):
        kk = eo((t - 1.0 - i * .5) / .35)
        if kk <= 0: continue
        xx, yy = 100 + (i % 2) * 470, 1400 + (i // 2) * 90
        d.ellipse((xx, yy, xx + 56, yy + 56), fill=(60, 180, 110, int(255 * kk))); d.text((xx + 28, yy + 30), '✓', font=F('Black', 36), fill=(255, 255, 255, int(255 * kk)), anchor='mm')
        d.text((xx + 76, yy + 8), s, font=F('SemiBold', 38), fill=(255, 255, 255, int(255 * kk)))
    pr = ease((t - 1.5) / 3.6); yy = 1640
    d.text((100, yy), 'Render 4K HDR', font=F('Bold', 36), fill=(255, 255, 255)); d.text((W - 100, yy), f'{int(pr * 100)}%', font=F('Bold', 36), fill=ACC, anchor='ra')
    d.rounded_rectangle((100, yy + 60, W - 100, yy + 88), 14, fill=(60, 56, 52)); d.rounded_rectangle((100, yy + 60, 100 + max(28, int((W - 200) * pr)), yy + 88), 14, fill=ACC)
    headline(b, [('Montujemy u siebie', (255, 255, 255)), ('na naszej farmie AI', ACC)], t, 260, 96, .1)
    return b
SHOW = ['dubaj', 'grimaud', 'wenecja', 'tropez_pip', 'burano']
def s5(t):  # 20–25: gotowe nawet na drugi dzień
    b = BG(t + 20, 0); d = ImageDraw.Draw(b)
    # telewizor 16:9 z gotowymi filmami
    tw_, th_ = 960, 540; x0, y0 = (W - tw_) // 2, 820
    k = back(t / .6)
    if k > 0:
        d.rounded_rectangle((x0 - 18, y0 - 18, x0 + tw_ + 18, y0 + th_ + 18), 26, fill=(8, 8, 8))
        seg = 4.8 / len(SHOW); i = min(len(SHOW) - 1, int(t / seg)); f = (t - i * seg) / seg
        cur = cover(IM[SHOW[i]], tw_, th_, 1.08 - .08 * f, .5, .5)
        if f > .8 and i + 1 < len(SHOW): cur = Image.blend(cur, cover(IM[SHOW[i + 1]], tw_, th_, 1.08), (f - .8) / .2)
        scr = cur.convert('RGBA'); scr.putalpha(rmask(tw_, th_, 10)); b.alpha_composite(scr, (x0, y0)); d = ImageDraw.Draw(b)
        d.rounded_rectangle((x0 + 24, y0 + 24, x0 + 190, y0 + 74), 12, fill=(0, 0, 0, 150)); d.text((x0 + 107, y0 + 49), '4K HDR', font=F('Bold', 28), fill=(255, 255, 255), anchor='mm')
        d.rectangle((W // 2 - 120, y0 + th_ + 18, W // 2 + 120, y0 + th_ + 60), fill=(8, 8, 8)); d.rounded_rectangle((W // 2 - 220, y0 + th_ + 60, W // 2 + 220, y0 + th_ + 76), 8, fill=(8, 8, 8))
    headline(b, [('Gotowe nawet', (255, 255, 255)), ('na drugi dzień', ACC)], t, 250, 116, .2)
    k = eo((t - 1.4) / .5)
    if k > 0:
        d = ImageDraw.Draw(b)
        d.text((W // 2, 1530), 'Ty odpoczywasz –', font=F('ser', 74), fill=(255, 255, 255, int(255 * k)), anchor='ma')
        d.text((W // 2, 1615), 'my spędzamy nad tym godziny', font=F('ser', 74), fill=(255, 255, 255, int(255 * k)), anchor='ma')
    return b
def s6(t):  # 25–29.5: link + oferta
    b = BG(t + 25, 1); d = ImageDraw.Draw(b)
    k = back(t / .5)
    if k > .3:
        w, h = int(880 * k), int(170 * k); x, y = (W - w) // 2, 560
        d.rounded_rectangle((x, y, x + w, y + h), h // 2, fill=(255, 255, 255))
        pr = ease((t - .5) / 1.3); d.rounded_rectangle((x + 14, y + 14, x + 14 + max(h - 28, int((w - 28) * pr)), y + h - 14), (h - 28) // 2, fill=ACC)
        if k > .95: d.text((W // 2, y + h // 2), 'Pobierz film 4K' if pr < 1 else '✓  Twój film jest gotowy', font=F('Bold', 52), fill=INK if pr < .5 else (255, 255, 255), anchor='mm')
    headline(b, [('Dostajesz link', (255, 255, 255)), ('do pobrania', ACC)], t, 200, 104, 0)
    k = eo((t - 1.0) / .5)
    if k > 0:
        d = ImageDraw.Draw(b); a = int(255 * k)
        d.text((W // 2, 880), 'Film do 10 min', font=F('Bold', 64), fill=(255, 255, 255, a), anchor='ma')
        d.text((W // 2, 965), '+ rolka 60 s gratis', font=F('Bold', 64), fill=(255, 255, 255, a), anchor='ma')
        d.text((W // 2, 1060), 'od', font=F('Medium', 50), fill=(255, 255, 255, a), anchor='ma')
        d.text((W // 2, 1110), PRICE, font=F('Black', 190), fill=ACC + (a,), anchor='ma')
    k = back((t - 1.8) / .5)
    if k > 0:
        s = 'Jedyna taka usługa w mieście'; f = F('Bold', 46); w = int(f.getlength(s) + 80)
        c = Image.new('RGBA', (w, 100)); dc = ImageDraw.Draw(c); dc.rounded_rectangle((0, 0, w - 1, 99), 50, fill=Y); dc.text((w / 2, 50), s, font=f, fill=INK, anchor='mm')
        c = c.rotate(-3, expand=True, resample=Image.BICUBIC); c = c.resize((max(1, int(c.width * k)), max(1, int(c.height * k))))
        b.alpha_composite(c, ((W - c.width) // 2, 1430 - c.height // 2))
    k = eo((t - 2.2) / .5)
    if k > 0:
        lw = 520; lg = LOGO.resize((lw, int(LOGO.height * lw / LOGO.width))); lg.putalpha(lg.getchannel('A').point(lambda v: int(v * k)))
        b.alpha_composite(lg, ((W - lw) // 2, 1540)); d = ImageDraw.Draw(b)
        d.text((W // 2, 1720), 'aiprints.pl/montaz-filmu', font=F('Bold', 54), fill=(255, 255, 255, int(255 * k)), anchor='ma')
        d.text((W // 2, 1800), 'Chorzów, ul. Okrężna 98B  ·  609 040 274', font=F('Medium', 36), fill=(255, 255, 255, int(200 * k)), anchor='ma')
    return b
SC = [(0, 5, s1), (5, 9.5, s2), (9.5, 14.5, s3), (14.5, 20, s4), (20, 25, s5), (25, 29.5, s6)]
def frame(t):
    for i, (a, e, f) in enumerate(SC):
        if a <= t < e or i == len(SC) - 1:
            im = f(t - a)
            # przejście: krótki biały „flash” i przesunięcie
            if i and t - a < .18:
                prev = SC[i - 1][2](SC[i - 1][1] - SC[i - 1][0] - .001); x = ease((t - a) / .18)
                im = Image.blend(prev, im, x)
            return im.convert('RGB')
if __name__ == '__main__':
    out = sys.argv[1]
    if '--sheet' in sys.argv:
        ts = [1.5, 3.5, 7, 12.5, 17.5, 23, 26.5, 29]; sh = Image.new('RGB', (270 * 4, 480 * 2))
        for i, t in enumerate(ts): sh.paste(frame(t).resize((270, 480)), ((i % 4) * 270, (i // 4) * 480))
        sh.save(out); sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for n in range(int(DUR * FPS)): p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait()
