# Montaż rolki „Jak zamówić w sklepie” 9:16 – klatki z Playwright (rec.cjs) + plansze, duże napisy, podświetlenie i „dotyk”.
# python3 comp.py <manifest.json> <vo_durations.json> <out.mp4>   (bez dźwięku; timeline → timeline.json obok out)
import json, sys, math, subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS = 30; CW, CH = 1080, 1920
SX, SY, SW, SH = 110, 300, 860, 1338   # ekran telefonu
DSF = 860 / 360
INK = (20, 18, 16); PAPER = (243, 241, 236); ACC = (232, 93, 36); MAG = (214, 40, 110)
FD = os.path.dirname(os.path.abspath(__file__)) + '/fonts/'
def F(w, s): return ImageFont.truetype(FD + {'b': 'InterDisplay-Bold.otf', 'k': 'InterDisplay-Black.otf', 'm': 'InterDisplay-Medium.otf', 's': 'InterDisplay-SemiBold.otf'}[w], s)
LOGO = Image.open(os.path.dirname(os.path.abspath(__file__)) + '/logo-white.png').convert('RGBA')

TITLES = {
 's02': ('', 'Strona główna sklepu'), 's03': ('KROK 1', 'Otwórz menu'), 's04': ('KROK 2', 'Wybierz dział'),
 's05': ('', 'Oglądamy produkty'), 's06': ('KROK 3', 'Wybierz produkt'), 's07': ('', 'Zdjęcia produktu'),
 's08': ('KROK 4', 'Wybierz wariant'), 's09': ('KROK 5', 'Wpisz tekst do graweru'), 's10': ('KROK 6', 'Dodaj zdjęcie'),
 's11': ('', 'Nie masz zdjęcia? Doślesz później'), 's12': ('KROK 7', 'Dodaj do koszyka'), 's13': ('KROK 8', 'Koszyk'),
 's14': ('KROK 9', 'Dane i dostawa'), 's15': ('KROK 10', 'Zgody i płatność'),
}
SUBFIX = [('siedemdziesiąt dziewięć złotych', '79 zł'), ('pięć złotych', '5 zł'), ('sześćset dziewięć, zero czterdzieści, dwieście siedemdziesiąt cztery', '609 040 274'), ('ej aj prints kropka pe el', 'aiprints.pl')]
def subtxt(t):
    for a, b in SUBFIX: t = t.replace(a, b)
    return t
VO = {k: subtxt(t) for k, t in json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/vo.json'))}

def wrap(d, txt, font, maxw):
    out, line = [], ''
    for w in txt.split():
        t = (line + ' ' + w).strip()
        if d.textlength(t, font=font) <= maxw: line = t
        else: out.append(line); line = w
    if line: out.append(line)
    return out

def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)

# ---------- tło stałe (pasek górny, ramka telefonu) ----------
def base():
    im = Image.new('RGB', (CW, CH), PAPER); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, CW, 270], fill=INK)
    for i, c in enumerate([(0, 174, 239), MAG, (255, 210, 0)]): d.rectangle([0 + i * 360, 262, 360 + i * 360, 270], fill=c)
    sh = Image.new('L', (CW, CH), 0); ImageDraw.Draw(sh).rounded_rectangle([SX - 14, SY - 6, SX + SW + 14, SY + SH + 22], 56, fill=110)
    im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(22)))
    d.rounded_rectangle([SX - 14, SY - 14, SX + SW + 14, SY + SH + 14], 52, fill=(30, 30, 32))
    return im
BASE = base()
MASK = Image.new('L', (SW, SH), 0); ImageDraw.Draw(MASK).rounded_rectangle([0, 0, SW - 1, SH - 1], 40, fill=255)

def header(im, scene):
    d = ImageDraw.Draw(im); k, t = TITLES.get(scene, ('', ''))
    x = 60
    if k:
        f = F('k', 40); w = d.textlength(k, font=f)
        d.rounded_rectangle([x, 44, x + w + 44, 104], 30, fill=ACC); d.text((x + 22, 50), k, font=f, fill='white')
    f = F('b', 72 if len(t) < 20 else 60)
    lines = wrap(d, t, f, 960)
    y = 122 if k else 80
    if not k and len(lines) == 1: y = 100
    for ln in lines[:2]: d.text((x, y), ln, font=f, fill='white'); y += f.size + 8

def subtitle(im, txt):
    if not txt: return
    d = ImageDraw.Draw(im); f = F('s', 50); lines = wrap(d, txt, f, 960)[:3]
    h = len(lines) * 62 + 36; y0 = 1668 + (232 - h) // 2
    d.rounded_rectangle([40, y0, CW - 40, y0 + h], 28, fill=INK)
    y = y0 + 16
    for ln in lines:
        w = d.textlength(ln, font=f); d.text(((CW - w) / 2, y), ln, font=f, fill='white'); y += 62

def sentences(txt):
    import re
    parts = [p.strip() for p in re.split(r'(?<=[.?!])\s+', txt) if p.strip()]
    # długie zdania dzielimy po dwukropku/przecinku, by mieściły się w 3 liniach
    out = []
    for p in parts:
        if len(p) > 95:
            cut = max(p.rfind(',', 0, 90), p.rfind(':', 0, 90))
            if cut > 20: out += [p[:cut + 1], p[cut + 1:].strip()]; continue
        out.append(p)
    return out

# ---------- ekran z zoomem, podświetleniem i dotykiem ----------
def screen(img, z=1.0, fx=SW / 2, fy=SH / 2):
    if z > 1.001:
        w, h = SW / z, SH / z; x0 = min(max(fx - w / 2, 0), SW - w); y0 = min(max(fy - h / 2, 0), SH - h)
        img = img.resize((SW, SH), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h)); return img, (x0, y0)
    return img, (0, 0)

def draw_hl(im, hl, z, off, t, pulse=True):
    d = ImageDraw.Draw(im, 'RGBA')
    x = SX + (hl['x'] * DSF - off[0]) * z; y = SY + (hl['y'] * DSF - off[1]) * z
    w = hl['w'] * DSF * z; h = hl['h'] * DSF * z; p = 10 + (4 * math.sin(t * 6) if pulse else 0)
    x0, y0, x1, y1 = max(SX + 4, x - p), max(SY + 4, y - p), min(SX + SW - 4, x + w + p), min(SY + SH - 4, y + h + p)
    if y1 <= y0 or x1 <= x0: return (SX + SW / 2, SY + SH / 2)
    d.rounded_rectangle([x0 - 6, y0 - 6, x1 + 6, y1 + 6], 30, outline=ACC + (90,), width=14)
    d.rounded_rectangle([x0, y0, x1, y1], 24, outline=ACC + (255,), width=8)
    return (min(x1 - 50, x + w / 2 + max(60, w * 0.3)), y1 - 8)

def draw_finger(im, x, y, press=0.0, ripple=None):
    d = ImageDraw.Draw(im, 'RGBA'); r = 38 - 8 * press
    if ripple is not None:
        rr = 40 + 120 * ripple; a = int(200 * (1 - ripple))
        d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=ACC + (a,), width=10)
    d.ellipse([x - r - 6, y - r - 6, x + r + 6, y + r + 6], fill=(255, 255, 255, 120))
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 170), outline=INK + (230,), width=6)

# ---------- plansze ----------
def card(kind, t):
    im = Image.new('RGB', (CW, CH), INK); d = ImageDraw.Draw(im)
    for i, c in enumerate([(0, 174, 239), MAG, (255, 210, 0)]): d.rectangle([i * 360, CH - 24, 360 + i * 360, CH], fill=c)
    lg = LOGO.copy(); lg.thumbnail((620, 300)); im.paste(lg, ((CW - lg.width) // 2, 260), lg)
    a = ease(t / 0.8)
    def ctext(txt, y, f, fill='white'):
        w = d.textlength(txt, font=f); d.text(((CW - w) / 2, y), txt, font=f, fill=fill)
    if kind == 's01':
        ctext('Jak zamówić', 640, F('k', 120)); ctext('prezent w sklepie', 780, F('k', 92)); ctext('internetowym?', 890, F('k', 92))
        d.rounded_rectangle([250, 1080, 830, 1180], 50, fill=ACC); ctext('Krok po kroku', 1098, F('b', 60))
        ctext('Spokojnie – pokażemy każde', 1300, F('m', 50), (220, 220, 220)); ctext('dotknięcie na ekranie.', 1364, F('m', 50), (220, 220, 220))
    elif kind == 's16':
        ctext('Co dalej?', 620, F('k', 110))
        items = [('1', 'Przygotujemy projekt'), ('2', 'Wyślemy go mailem do akceptacji'), ('3', 'Grawerujemy dopiero po Twojej zgodzie'), ('4', 'Wysyłamy paczkę')]
        y = 820
        for i, (n, s) in enumerate(items):
            k = ease((t - 0.6 - i * 1.4) / 0.5)
            if k <= 0: continue
            d.ellipse([90, y, 190, y + 100], fill=ACC); w = d.textlength(n, font=F('k', 60)); d.text((140 - w / 2, y + 12), n, font=F('k', 60), fill='white')
            for j, ln in enumerate(wrap(d, s, F('b', 54), 780)): d.text((220, y + 18 + j * 64), ln, font=F('b', 54), fill='white')
            y += 190
    elif kind == 's17':
        ctext('Masz pytanie?', 600, F('k', 100)); ctext('Zadzwoń – chętnie pomożemy', 730, F('m', 54), (220, 220, 220))
        d.rounded_rectangle([110, 880, 970, 1060], 40, fill='white'); ctext('609 040 274', 905, F('k', 112), INK)
        ctext('pn–pt 9:00–17:00', 1110, F('m', 50), (220, 220, 220))
        ctext('aiprints.pl', 1290, F('k', 110), (255, 210, 0))
        ctext('Pracownia w Chorzowie, ul. Okrężna 98B', 1460, F('m', 42), (200, 200, 200))
    return im

# ---------- planowanie czasu ----------
def plan(M, dur):
    scenes = ['s01'] + sorted({m['s'] for m in M}) + ['s16', 's17']
    TL = []; t0 = 0.0
    for s in scenes:
        vo = dur[s]; target = vo + 1.3 + (0.6 if s == 's01' else 0)
        segs = [m for m in M if m['s'] == s]
        if not segs:
            T = target + (1.0 if s == 's17' else 0); TL.append({'s': s, 't0': t0, 'T': T, 'vo': vo, 'segs': [{'k': 'card', 'T': T}]}); t0 += T; continue
        fixed = sum(len(m['fs']) / FPS for m in segs if m['k'] == 'seq')
        stills = [m for m in segs if m['k'] == 'still']
        mins = []
        for m in stills:
            if m.get('tap') or ('hl' in m and not m.get('tap')): mins.append(2.3)
            elif m.get('after'): mins.append(1.0)
            else: mins.append(1.0)
        base_sum = fixed + sum(mins); extra = max(0, target - base_sum)
        wts = [0.5 if m.get('tap') else 1.0 for m in stills]; ws = sum(wts) or 1
        out = []; si = 0
        for m in segs:
            if m['k'] == 'seq': out.append({**m, 'T': len(m['fs']) / FPS})
            else: out.append({**m, 'T': mins[si] + extra * wts[si] / ws}); si += 1
        T = sum(o['T'] for o in out)
        TL.append({'s': s, 't0': t0, 'T': T, 'vo': vo, 'segs': out}); t0 += T
    return TL

def render(TL, out):
    total = sum(sc['T'] for sc in TL); N = int(round(total * FPS))
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{CW}x{CH}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    finger = [SX + SW * 0.7, SY + SH * 0.9]; zoom = [1.0, SW / 2, SH / 2]
    cache = {}
    def load(f):
        if f not in cache:
            if len(cache) > 40: cache.clear()
            cache[f] = Image.open(f).convert('RGB').resize((SW, SH), Image.LANCZOS) if Image.open(f).size != (SW, SH) else Image.open(f).convert('RGB')
        return cache[f]
    for sc in TL:
        s = sc['s']; nfr = int(round((sc['t0'] + sc['T']) * FPS)) - int(round(sc['t0'] * FPS))
        sents = sentences(VO[s]); L = sum(len(x) for x in sents); vo0 = 0.35
        bounds = []; acc = 0
        for x in sents: bounds.append((vo0 + sc['vo'] * acc / L, x)); acc += len(x)
        def sub_at(lt):
            cur = sents[0] if sents else ''
            for b, x in bounds:
                if lt >= b - 0.05: cur = x
            return cur
        # rozkład segmentów na klatki
        seg_frames = []; tt = 0
        for g in sc['segs']: seg_frames.append((tt, g)); tt += g['T']
        for i in range(nfr):
            lt = i / FPS
            gi = max(j for j, (st, g) in enumerate(seg_frames) if lt >= st - 1e-6)
            st, g = seg_frames[gi]; gt = lt - st
            if g['k'] == 'card':
                im = card(s, lt)
                subtitle(im, sub_at(lt)); p.stdin.write(im.tobytes()); continue
            im = BASE.copy(); header(im, s)
            if g['k'] == 'seq':
                fr = g['fs'][min(len(g['fs']) - 1, int(gt * FPS))]
                z = zoom[0] + (1 - zoom[0]) * ease(gt / 0.5) if zoom[0] > 1 else 1.0
                scr, off = screen(load(fr), z, zoom[1], zoom[2])
                if gt >= 0.5: zoom[0] = 1.0
                im.paste(scr, (SX, SY), MASK)
            else:
                hl = g.get('hl'); T = g['T']
                if hl and not g.get('noTap', False) or hl and g.get('noTap'):
                    fx = (hl['x'] + hl['w'] / 2) * DSF; fy = (hl['y'] + hl['h'] / 2) * DSF
                    zt = 1.0 + 0.28 * ease((gt - 0.2) / 0.7) if hl['w'] * DSF < SW * 0.8 else 1.0
                    scr, off = screen(load(g['f']), zt, fx, fy); im.paste(scr, (SX, SY), MASK)
                    cx, cy = draw_hl(im, hl, zt, off, gt)
                    if g.get('tap'):
                        k = ease((gt - 0.3) / 0.9); fxp = finger[0] + (cx - finger[0]) * k; fyp = finger[1] + (cy - finger[1]) * k
                        press = ease((gt - (T - 0.6)) / 0.15); rip = (gt - (T - 0.5)) / 0.5 if gt > T - 0.5 else None
                        draw_finger(im, fxp, fyp, press, rip)
                        if i == nfr - 1 or gt + 1 / FPS >= T: finger[:] = [fxp, fyp]
                    zoom[:] = [zt, fx, fy]
                elif g.get('after'):
                    z = zoom[0] + (1 - zoom[0]) * ease(gt / 0.6) if zoom[0] > 1 else 1.0
                    scr, off = screen(load(g['f']), z, zoom[1], zoom[2]); im.paste(scr, (SX, SY), MASK)
                    if gt < 0.4: draw_finger(im, finger[0], finger[1], 1 - gt / 0.4)
                    if gt + 1 / FPS >= T: zoom[0] = 1.0
                else:
                    im.paste(load(g['f']), (SX, SY), MASK)
            subtitle(im, sub_at(lt))
            p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()
    return total

if __name__ == '__main__':
    M = json.load(open(sys.argv[1])); dur = json.load(open(sys.argv[2])); out = sys.argv[3]
    TL = plan(M, dur)
    json.dump([{'s': sc['s'], 't0': round(sc['t0'], 3), 'T': round(sc['T'], 3), 'vo': sc['vo']} for sc in TL], open(os.path.splitext(out)[0] + '-timeline.json', 'w'), indent=1)
    if len(sys.argv) > 4:  # podgląd: tylko wybrane sceny
        TL = [sc for sc in TL if sc['s'] in sys.argv[4].split(',')]
    print('czas', round(render(TL, out), 1), 's')
