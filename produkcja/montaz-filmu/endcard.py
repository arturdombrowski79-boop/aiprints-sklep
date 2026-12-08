# Plansza końcowa do doklejania na końcu filmów: „Zmontowane w pracowni AiPrints.pl” + link i QR.
# python3 endcard.py out.mp4 [16x9|9x16] [skala] [fps]   np. 16x9 2 50 → 3840×2160 50p (do filmów 4K z Osmo/Sony)
# Wejście i wyjście z czerni (łagodnie po ostatnim ujęciu filmu), 6 s, cicha ścieżka stereo (łatwy concat).
import sys, os, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_argv = sys.argv; sys.argv = ['x']
import reel as R
sys.argv = _argv
from reel import Image, ImageDraw, F, ACC, LOGO, eo, back
import segno
ORI = sys.argv[2] if len(sys.argv) > 2 else '16x9'
S = float(sys.argv[3]) if len(sys.argv) > 3 else 1
FPS = int(sys.argv[4]) if len(sys.argv) > 4 else 30
W0, H0 = (1920, 1080) if ORI == '16x9' else (1080, 1920)
W, H = int(W0 * S), int(H0 * S); DUR = 6.0
URL = 'aiprints.pl/montaz-filmu'
QR_URL = 'https://aiprints.pl/montaz-filmu?utm_source=film&utm_medium=plansza&utm_campaign=montaz-filmu'
R.W, R.H = W, H
def qr_img(px):
    q = segno.make(QR_URL, error='m'); m = q.matrix; n = len(m) + 4; cell = max(1, px // n)
    im = Image.new('RGB', (n * cell, n * cell), (255, 255, 255)); d = ImageDraw.Draw(im)
    for y, row in enumerate(m):
        for x, v in enumerate(row):
            if v: d.rectangle(((x + 2) * cell, (y + 2) * cell, (x + 3) * cell - 1, (y + 3) * cell - 1), fill=(0, 0, 0))
    return im
QR = qr_img(int(230 * S))
BGI = R.bg(2.0, 0)  # statyczne tło (bez migotania przy 4K)
def fade_in(im, k, x, y, base, dy=0):
    if k <= 0: return
    im = im.copy(); a = im.getchannel('A').point(lambda v: int(v * min(1, k))); im.putalpha(a)
    base.alpha_composite(im, (int(x), int(y + dy * (1 - k))))
def txt(s, f, fill):
    w = int(f.getlength(s)) + 20; h = int(f.size * 1.4)
    im = Image.new('RGBA', (w, h)); ImageDraw.Draw(im).text((10, 0), s, font=f, fill=fill); return im
L1 = txt('Zmontowane w pracowni', F('ser', int(70 * S)), (255, 255, 255, 235))
LW = int((900 if ORI == '16x9' else 820) * S); LG = LOGO.resize((LW, int(LOGO.height * LW / LOGO.width)), Image.LANCZOS)
L3 = txt(URL, F('Bold', int(58 * S)), ACC + (255,))
L4 = txt('Twoje nagrania też mogą stać się filmem', F('Medium', int(36 * S)), (255, 255, 255, 200))
QRC = Image.new('RGBA', (QR.width + int(24 * S), QR.height + int(70 * S)), (0, 0, 0, 0)); dq = ImageDraw.Draw(QRC)
dq.rounded_rectangle((0, 0, QRC.width - 1, QRC.height - 1), int(18 * S), fill=(255, 255, 255, 255)); QRC.paste(QR, (int(12 * S), int(12 * S)))
dq.text((QRC.width // 2, QR.height + int(20 * S)), 'zeskanuj', font=F('SemiBold', int(30 * S)), fill=(20, 18, 16), anchor='ma')
def frame(t):
    b = BGI.copy(); cx = W // 2
    if ORI == '16x9': y1, yl, y3, y4 = 250 * S, 360 * S, 360 * S + LG.height + 50 * S, 360 * S + LG.height + 140 * S
    else: y1, yl, y3, y4 = 560 * S, 680 * S, 680 * S + LG.height + 60 * S, 680 * S + LG.height + 150 * S
    fade_in(L1, eo((t - .3) / .6), cx - L1.width // 2, y1, b, 30 * S)
    k = back((t - .55) / .7)
    if k > 0:
        sc = .85 + .15 * min(1, k); lg = LG.resize((max(1, int(LG.width * sc)), max(1, int(LG.height * sc))))
        fade_in(lg, min(1, k * 1.5), cx - lg.width // 2, yl + (LG.height - lg.height) / 2, b)
    fade_in(L3, eo((t - 1.1) / .6), cx - L3.width // 2, y3, b, 30 * S)
    fade_in(L4, eo((t - 1.4) / .6), cx - L4.width // 2, y4, b, 20 * S)
    if ORI == '16x9': qx, qy = W - QRC.width - 90 * S, H - QRC.height - 80 * S
    else: qx, qy = cx - QRC.width // 2, H - QRC.height - 200 * S
    fade_in(QRC, eo((t - 1.7) / .6), qx, qy, b, 20 * S)
    im = b.convert('RGB')
    v = min(1, eo(t / .6), eo((DUR - t) / .7))  # z czerni i do czerni
    if v < 1: im = Image.blend(Image.new('RGB', im.size), im, v)
    return im
if __name__ == '__main__':
    out = sys.argv[1]
    if out.endswith('.jpg'): frame(3.0).save(out, quality=88); sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                          '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for n in range(int(DUR * FPS)): p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait()
