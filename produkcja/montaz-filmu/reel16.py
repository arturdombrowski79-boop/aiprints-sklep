# Reklama 16:9 (Signage, YouTube) „Montaż filmu” – ten sam scenariusz i czasy scen co reel.py (lektor vo1..vo6 pasuje),
# ale układ zaprojektowany od nowa pod poziom: tekst po lewej, obraz po prawej. Nic nie jest rozciągane z 9:16.
# python3 reel16.py out.mp4 [--sheet sheet.jpg]   (1920×1080, 30 kl/s, 29,5 s)
import sys, os, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_argv = sys.argv; sys.argv = ['x']
import reel as R
sys.argv = _argv
from reel import Image, ImageDraw, ImageEnhance, F, INK, ACC, Y, PRICE, ease, eo, back, IM, LOGO, cover, rmask, paste_card, text, chip
W, H, FPS, DUR = 1920, 1080, 30, 29.5
R.W, R.H = W, H  # tło (bg) i helpery liczą się w 16:9
BG = R.BG
LX = 480  # środek kolumny tekstu

def headline(base, lines, t, y, size=96, t0=0., cx=LX):
    f = F('Black', size)
    for i, (s, col) in enumerate(lines):
        k = eo((t - t0 - i * .18) / .45)
        if k <= 0: continue
        layer = Image.new('RGBA', (960, size + 60)); dl = ImageDraw.Draw(layer)
        text(dl, (480, 10), s, f, col + (255,), anchor='ma')
        layer.putalpha(layer.getchannel('A').point(lambda v: int(v * k)))
        base.alpha_composite(layer, (cx - 480, int(y + i * (size * 1.08) + (1 - k) * 60)))

TILES, NAMES, YEARS = R.TILES, R.NAMES, R.YEARS
def tile_pos(i, t):
    c, r = i % 4, i // 4; return 990 + c * 225, 150 + r * 260 - t * 14
def s1(t):
    b = BG(t, 0)
    for i, n in enumerate(TILES):
        k = eo((t - .1 - i * .05) / .5)
        if k <= 0: continue
        x, y = tile_pos(i, t); im = ImageEnhance.Brightness(ImageEnhance.Color(cover(IM[n], 205, 230)).enhance(.25)).enhance(.75)
        paste_card(b, im, x, y + (1 - k) * 100, 205, 230, 18, alpha=k)
        ImageDraw.Draw(b).text((x + 12, y + 196 + (1 - k) * 100), NAMES[i], font=F('Medium', 20), fill=(255, 255, 255, int(220 * k)))
    headline(b, [('Nagrania z wakacji', (255, 255, 255)), ('leżą od lat?', ACC)], t, 300, 92, .3)
    k = eo((t - 1.6) / .5)
    if k > 0:
        d = ImageDraw.Draw(b); x0, x1, y0 = 150, 810, 760 - int(30 * (1 - k)); pul = .6 + .4 * math.sin(t * 7)
        d.rounded_rectangle((x0 - 30, y0 - 70, x1 + 30, y0 + 50), 30, fill=(255, 255, 255, int(235 * k)))
        d.text((x0, y0 - 52), 'Pamięć telefonu', font=F('SemiBold', 30), fill=INK); d.text((x1, y0 - 52), '98% zajęte', font=F('Bold', 30), fill=(210, 40, 40), anchor='ra')
        d.rounded_rectangle((x0, y0, x1, y0 + 22), 11, fill=(225, 225, 225)); d.rounded_rectangle((x0, y0, x0 + int((x1 - x0) * .98 * eo((t - 1.6) / 1.2)), y0 + 22), 11, fill=(int(210 * pul + 40), 40, 40))
    return b
def s2(t):
    b = BG(t + 5, 0); cx, cy = 1420, 540
    for i, n in enumerate(TILES):
        x, y = tile_pos(i, 5 + t); kk = ease((t - i * .05) / .9)
        if kk >= .98: continue
        tx, ty = x + (cx - 102 - x) * kk, y + (cy - 115 - y) * kk; sc = 1 - .75 * kk
        im = ImageEnhance.Color(cover(IM[n], 205, 230)).enhance(.25 + .75 * kk)
        paste_card(b, im, tx + 102 * (1 - sc), ty + 115 * (1 - sc), int(205 * sc), int(230 * sc), 18, alpha=1 - kk * .6, rot=(i - 5) * 4 * kk)
    k = back((t - .7) / .6)
    if k > 0:
        d = ImageDraw.Draw(b); r = int(170 * k); pul = 1 + .04 * math.sin(t * 6)
        d.ellipse((cx - r * pul, cy - r * pul, cx + r * pul, cy + r * pul), fill=ACC)
        d.text((cx, cy + 6), '↓', font=F('Black', max(4, int(170 * k))), fill=(255, 255, 255), anchor='mm')
    headline(b, [('Przyślij je', (255, 255, 255)), ('do nas', ACC)], t, 200, 104, .2)
    for i, s in enumerate(['telefon', 'aparat', 'kamera sportowa', 'dron', 'stara kamera']):
        chip(b, [300, 640, 330, 700, 480][i], [560, 560, 680, 680, 800][i], s, eo((t - 1.4 - i * .15) / .4), size=44)
    k = eo((t - 2.6) / .5)
    if k > 0: ImageDraw.Draw(b).text((LX, 920), 'link  ·  pendrive  ·  dysk w pracowni', font=F('Medium', 36), fill=(255, 255, 255, int(200 * k)), anchor='ma')
    return b
ROUTE = [(1640, 250, 'Chorzów'), (1450, 480, 'Wiedeń'), (1170, 820, 'Wenecja'), (1270, 740, 'Burano')]
def s3(t):
    b = BG(t + 9.5, 1)
    k = eo(t / .5); x0, y0, x1, y1 = 960, 100, 1860, 980
    pan = Image.new('RGBA', (x1 - x0, y1 - y0), (18, 32, 52, int(250 * k))); dp = ImageDraw.Draw(pan)
    for gx in range(0, pan.width, 90): dp.line((gx, 0, gx, pan.height), fill=(60, 90, 130, 70), width=2)
    for gy in range(0, pan.height, 90): dp.line((0, gy, pan.width, gy), fill=(60, 90, 130, 70), width=2)
    coast = [(960, 900), (1060, 870), (1170, 880), (1260, 800), (1400, 880), (1560, 960), (1620, 980)]
    dp.polygon([(x - x0, y - y0) for x, y in coast] + [(0, y1 - y0)], fill=(30, 70, 120, int(220 * k)))
    pan.putalpha(Image.composite(pan.getchannel('A'), Image.new('L', pan.size, 0), rmask(pan.width, pan.height, 36)))
    b.alpha_composite(pan, (x0, y0)); d = ImageDraw.Draw(b)
    pr = ease((t - .8) / 2.6); seg = len(ROUTE) - 1; L = pr * seg
    for i in range(seg):
        if L <= i: break
        a, c = ROUTE[i], ROUTE[i + 1]; f = min(1, L - i); ex, ey = a[0] + (c[0] - a[0]) * f, a[1] + (c[1] - a[1]) * f
        n = int(math.hypot(ex - a[0], ey - a[1]) / 20)
        for j in range(n + 1):
            px, py = a[0] + (ex - a[0]) * j / max(n, 1), a[1] + (ey - a[1]) * j / max(n, 1); d.ellipse((px - 6, py - 6, px + 6, py + 6), fill=ACC)
    for i, (px, py, nm) in enumerate(ROUTE):
        kk = back((L - i + .15) / .4) if i else back((t - .6) / .4)
        if kk <= 0: continue
        r = 20 * kk; d.ellipse((px - r - 7, py - r - 7, px + r + 7, py + r + 7), fill=(255, 255, 255)); d.ellipse((px - r, py - r, px + r, py + r), fill=ACC)
        right = nm in ('Wenecja', 'Chorzów'); text(d, (px - 36, py - 22) if right else (px + 36, py - 22), nm, F('Bold', 40), anchor='ra' if right else 'la')
    for i, (n, rot, tt) in enumerate([('wenecja', -6, 2.6), ('burano', 5, 3.2)]):
        kk = back((t - tt) / .5)
        if kk <= 0: continue
        pol = Image.new('RGB', (230, 330), (255, 255, 255)); pol.paste(cover(IM[n], 210, 280), (10, 10))
        ImageDraw.Draw(pol).text((115, 308), ['45.437° N  12.333° E', '45.485° N  12.417° E'][i], font=F('Medium', 16), fill=INK, anchor='mm')
        px, py = [(1010, 300), (1560, 560)][i]
        paste_card(b, pol, px + 115 * (1 - kk), py + 165 * (1 - kk), int(230 * kk), int(330 * kk), 6, rot=rot)
    headline(b, [('Masz zdjęcia?', (255, 255, 255)), ('Z ich GPS zrobimy', (255, 255, 255)), ('mapę Twojej trasy', ACC)], t, 300, 80, .2)
    return b
def s4(t):
    b = BG(t + 14.5, 2); d = ImageDraw.Draw(b)
    x0, y0, x1 = 960, 150, 1860
    k = eo(t / .4); d.rounded_rectangle((x0, y0, x1, y0 + 600), 32, fill=(32, 30, 28, int(255 * k)))
    tl0 = x0 + 170; tw = x1 - 30 - tl0
    for r, (nm, clips) in enumerate(R.TRACKS):
        ty = y0 + 40 + r * 135; d.text((x0 + 28, ty + 38), nm, font=F('Bold', 24), fill=(190, 185, 175, int(255 * k)))
        d.rounded_rectangle((tl0, ty, x1 - 30, ty + 105), 12, fill=(48, 45, 42, int(255 * k)))
        if clips:
            cw = tw / len(clips)
            for j, n in enumerate(clips):
                kk = eo((t - .3 - j * .22 - r * .4) / .45)
                if kk <= 0: continue
                paste_card(b, cover(IM[n], int(cw - 8), 101), tl0 + j * cw + (1 - kk) * 400 + 4, ty + 2, int(cw - 8), 101, 9, shadow=False, alpha=kk)
            d = ImageDraw.Draw(b)
        elif nm == 'MUZYKA':
            n = int(110 * eo((t - 1.2) / .8))
            for j in range(n):
                xx = tl0 + 10 + j * (tw - 20) / 110; a = 10 + 36 * abs(math.sin(j * .7) * math.sin(j * .13 + 1))
                d.line((xx, ty + 52 - a, xx, ty + 52 + a), fill=(120, 200, 150), width=4)
        else:
            for j, s in enumerate(['Wenecja · 7 kwietnia', 'Burano', 'Powrót']):
                if eo((t - 1.6 - j * .25) / .4) <= 0: continue
                xx = tl0 + 10 + j * tw / 3; d.rounded_rectangle((xx, ty + 24, xx + tw / 3 - 20, ty + 82), 10, fill=(90, 70, 160)); d.text((xx + 14, ty + 38), s, font=F('SemiBold', 22), fill=(255, 255, 255))
    ph = tl0 + tw * ease((t - .5) / 4.6); d.line((ph, y0 + 25, ph, y0 + 575), fill=ACC, width=5); d.polygon([(ph - 13, y0 + 18), (ph + 13, y0 + 18), (ph, y0 + 37)], fill=ACC)
    for i, s in enumerate(['najlepsze ujęcia', 'kolory i jasność', 'muzyka i napisy', 'mapa trasy']):
        kk = eo((t - 1.0 - i * .5) / .35)
        if kk <= 0: continue
        xx, yy = 110 + (i % 2) * 420, 560 + (i // 2) * 90
        d.ellipse((xx, yy, xx + 54, yy + 54), fill=(60, 180, 110, int(255 * kk))); d.text((xx + 27, yy + 29), '✓', font=F('Black', 34), fill=(255, 255, 255, int(255 * kk)), anchor='mm')
        d.text((xx + 72, yy + 8), s, font=F('SemiBold', 36), fill=(255, 255, 255, int(255 * kk)))
    pr = ease((t - 1.5) / 3.6); yy = 840; xa, xb = 110, 850
    d.text((xa, yy), 'Render 4K HDR', font=F('Bold', 34), fill=(255, 255, 255)); d.text((xb, yy), f'{int(pr * 100)}%', font=F('Bold', 34), fill=ACC, anchor='ra')
    d.rounded_rectangle((xa, yy + 56, xb, yy + 82), 13, fill=(60, 56, 52)); d.rounded_rectangle((xa, yy + 56, xa + max(26, int((xb - xa) * pr)), yy + 82), 13, fill=ACC)
    headline(b, [('Montujemy u siebie', (255, 255, 255)), ('na naszej farmie AI', ACC)], t, 230, 84, .1)
    return b
def s5(t):
    b = BG(t + 20, 0); d = ImageDraw.Draw(b)
    tw_, th_ = 860, 484; x0, y0 = 980, 230
    if back(t / .6) > 0:
        d.rounded_rectangle((x0 - 16, y0 - 16, x0 + tw_ + 16, y0 + th_ + 16), 24, fill=(8, 8, 8))
        seg = 4.8 / len(R.SHOW); i = min(len(R.SHOW) - 1, int(t / seg)); f = (t - i * seg) / seg
        cur = cover(IM[R.SHOW[i]], tw_, th_, 1.08 - .08 * f)
        if f > .8 and i + 1 < len(R.SHOW): cur = Image.blend(cur, cover(IM[R.SHOW[i + 1]], tw_, th_, 1.08), (f - .8) / .2)
        scr = cur.convert('RGBA'); scr.putalpha(rmask(tw_, th_, 10)); b.alpha_composite(scr, (x0, y0)); d = ImageDraw.Draw(b)
        d.rounded_rectangle((x0 + 22, y0 + 22, x0 + 180, y0 + 70), 12, fill=(0, 0, 0, 150)); d.text((x0 + 101, y0 + 46), '4K HDR', font=F('Bold', 26), fill=(255, 255, 255), anchor='mm')
        mx = x0 + tw_ // 2; d.rectangle((mx - 100, y0 + th_ + 16, mx + 100, y0 + th_ + 56), fill=(8, 8, 8)); d.rounded_rectangle((mx - 190, y0 + th_ + 54, mx + 190, y0 + th_ + 70), 8, fill=(8, 8, 8))
    headline(b, [('Gotowe nawet', (255, 255, 255)), ('na drugi dzień', ACC)], t, 270, 104, .2)
    k = eo((t - 1.4) / .5)
    if k > 0:
        d = ImageDraw.Draw(b)
        d.text((LX, 560), 'Ty odpoczywasz –', font=F('ser', 62), fill=(255, 255, 255, int(255 * k)), anchor='ma')
        d.text((LX, 635), 'my spędzamy nad tym godziny', font=F('ser', 62), fill=(255, 255, 255, int(255 * k)), anchor='ma')
    return b
def s6(t):
    b = BG(t + 25, 1); d = ImageDraw.Draw(b)
    headline(b, [('Dostajesz link', (255, 255, 255)), ('do pobrania', ACC)], t, 150, 96, 0)
    k = back(t / .5)
    if k > .3:
        w, h = int(760 * k), int(140 * k); x, y = LX - w // 2, 420
        d.rounded_rectangle((x, y, x + w, y + h), h // 2, fill=(255, 255, 255))
        pr = ease((t - .5) / 1.3); d.rounded_rectangle((x + 12, y + 12, x + 12 + max(h - 24, int((w - 24) * pr)), y + h - 12), (h - 24) // 2, fill=ACC)
        if k > .95: d.text((LX, y + h // 2), 'Pobierz film 4K' if pr < 1 else '✓  Twój film jest gotowy', font=F('Bold', 46), fill=INK if pr < .5 else (255, 255, 255), anchor='mm')
    k = back((t - 1.8) / .5)
    if k > 0:
        s = 'Jedyna taka usługa w mieście'; f = F('Bold', 42); w = int(f.getlength(s) + 80)
        c = Image.new('RGBA', (w, 92)); dc = ImageDraw.Draw(c); dc.rounded_rectangle((0, 0, w - 1, 91), 46, fill=Y); dc.text((w / 2, 46), s, font=f, fill=INK, anchor='mm')
        c = c.rotate(-3, expand=True, resample=Image.BICUBIC); c = c.resize((max(1, int(c.width * k)), max(1, int(c.height * k))))
        b.alpha_composite(c, (LX - c.width // 2, 700 - c.height // 2))
    RX = 1420; k = eo((t - 1.0) / .5)
    if k > 0:
        d = ImageDraw.Draw(b); a = int(255 * k)
        d.text((RX, 130), 'Film do 10 min', font=F('Bold', 60), fill=(255, 255, 255, a), anchor='ma')
        d.text((RX, 210), '+ rolka 60 s gratis', font=F('Bold', 60), fill=(255, 255, 255, a), anchor='ma')
        d.text((RX, 300), 'od', font=F('Medium', 46), fill=(255, 255, 255, a), anchor='ma')
        d.text((RX, 345), PRICE, font=F('Black', 180), fill=ACC + (a,), anchor='ma')
    k = eo((t - 2.2) / .5)
    if k > 0:
        lw = 460; lg = LOGO.resize((lw, int(LOGO.height * lw / LOGO.width))); lg.putalpha(lg.getchannel('A').point(lambda v: int(v * k)))
        b.alpha_composite(lg, (RX - lw // 2, 640)); d = ImageDraw.Draw(b)
        d.text((RX, 800), 'aiprints.pl/montaz-filmu', font=F('Bold', 52), fill=(255, 255, 255, int(255 * k)), anchor='ma')
        d.text((RX, 875), 'Chorzów, ul. Okrężna 98B  ·  609 040 274', font=F('Medium', 34), fill=(255, 255, 255, int(200 * k)), anchor='ma')
    return b
SC = [(0, 5, s1), (5, 9.5, s2), (9.5, 14.5, s3), (14.5, 20, s4), (20, 25, s5), (25, 29.5, s6)]
def frame(t):
    for i, (a, e, f) in enumerate(SC):
        if a <= t < e or i == len(SC) - 1:
            im = f(t - a)
            if i and t - a < .18:
                prev = SC[i - 1][2](SC[i - 1][1] - SC[i - 1][0] - .001); im = Image.blend(prev, im, ease((t - a) / .18))
            return im.convert('RGB')
if __name__ == '__main__':
    out = sys.argv[1]
    if '--sheet' in sys.argv:
        ts = [1.8, 3.8, 7.5, 13.5, 18.5, 23, 26.5, 29]; sh = Image.new('RGB', (480 * 2, 270 * 4))
        for i, t in enumerate(ts): sh.paste(frame(t).resize((480, 270)), ((i % 2) * 480, (i // 2) * 270))
        sh.save(out, quality=82); sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for n in range(int(DUR * FPS)): p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait()
