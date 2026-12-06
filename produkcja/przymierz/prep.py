# Przygotowanie scen do „Przymierz zdjęcie” (/przymierz-zdjecie).
# Źródła: src/*.jpg – sceny Magnific (5.12.2026, 1024×768) + maski SAM; makiety bez tła z public/img/mk.
# Wynik: public/img/przymierz/<id>.jpg (tło), <id>-shade.jpg (cieniowanie do multiply), <id>-front.webp (to, co przed zdjęciem), <id>-mask.png (kształt).
# Uruchom: python3 produkcja/przymierz/prep.py  (z katalogu repo)
import os, numpy as np
from PIL import Image, ImageFilter, ImageDraw
R = os.path.dirname(os.path.abspath(__file__)); SRC = R + '/src/'; OUT = os.path.abspath(R + '/../../public/img/przymierz') + '/'
MK = os.path.abspath(R + '/../../public/img/mk') + '/'
os.makedirs(OUT, exist_ok=True)
L = lambda im: np.asarray(im.convert('L')).astype(np.float32) / 255
def save_shade(arr, name): Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).save(OUT + name + '-shade.jpg', quality=82)
def save_front(rgb, alpha, name, blur=1.2):
  a = Image.fromarray((np.clip(alpha, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur))
  im = rgb.convert('RGBA'); im.putalpha(a); im.save(OUT + name + '-front.webp', quality=86, method=6)
def mask_png(arr, name, blur=1.0):
  a = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur))
  im = Image.new('RGBA', a.size, (0, 0, 0, 255)); im.putalpha(a); im.save(OUT + name + '-mask.png', optimize=True)

# 1. fototapeta – ściana y 0..690, przed nią sofa, drzewko i podłoga
b = Image.open(SRC + 'tapeta.jpg').convert('RGB'); b.save(OUT + 'tapeta.jpg', quality=84)
g = L(b); wall = g[:690]; ref = np.percentile(wall, 97)
sh = np.ones_like(g); sh[:690] = np.clip(g[:690] / ref, 0, 1) ** 0.9; save_shade(sh, 'tapeta')
fg = np.maximum(L(Image.open(SRC + 'sofa_m.jpg')), L(Image.open(SRC + 'plant_m.jpg')))
fg[688:] = 1; save_front(b, (fg > .5).astype(np.float32), 'tapeta', 1.0)

# 2. szkło – panel 148..905 × 64..528; przód: śruby + odbicie okna
b = Image.open(SRC + 'szklo.jpg').convert('RGB'); b.save(OUT + 'szklo.jpg', quality=84)
g = L(b); P = g[64:528, 148:905]; med = np.median(P)
al = np.zeros_like(g); al[64:528, 148:905] = np.clip((P - med) / max(1e-3, P.max() - med), 0, 1) * .55
m = Image.new('L', b.size, 0); d = ImageDraw.Draw(m)
for x, y in [(175, 90), (877, 90), (175, 500), (877, 500)]: d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=255)
d.rectangle([146, 62, 907, 66], fill=180); d.rectangle([146, 526, 907, 531], fill=200); d.rectangle([146, 62, 150, 531], fill=180); d.rectangle([903, 62, 907, 531], fill=180)
mm = np.asarray(m).astype(np.float32) / 255; al = np.maximum(al, mm)
rgb = np.asarray(b).astype(np.float32); white = np.full_like(rgb, 255); w = mm[..., None]
mix = (rgb * w + white * (1 - w)).astype(np.uint8); save_front(Image.fromarray(mix), al, 'szklo', .6)

# 3. łupek – kształt z maski, cieniowanie = faktura kamienia
b = Image.open(SRC + 'lupek.jpg').convert('RGB'); b.save(OUT + 'lupek.jpg', quality=84)
mk = L(Image.open(SRC + 'lupek_m.jpg')); mask_png((mk > .5).astype(np.float32), 'lupek', 1.2)
g = L(b); S = g[mk > .5]; lo, hi = np.percentile(S, 3), np.percentile(S, 99)
save_shade(.62 + .38 * np.clip((g - lo) / (hi - lo), 0, 1), 'lupek')

# 4. kryształ K9 i laptop – efekty liczone w przeglądarce
for n in ['k9', 'laptop']: Image.open(SRC + n + '.jpg').convert('RGB').save(OUT + n + '.jpg', quality=84)

# 5. makiety bez tła (kreator) na jasnym tle studyjnym 1024×1024
def studio(name, out, area, shade=False, gloss=False):
  im = Image.open(MK + name + '.webp').convert('RGBA').resize((1024, 1024), Image.LANCZOS)
  y = np.linspace(0, 1, 1024)[:, None]; bg = (238 - 18 * y) * np.ones((1, 1024)); bg = np.stack([bg, bg + 1, bg + 3], -1).clip(0, 255).astype(np.uint8)
  base = Image.fromarray(bg).convert('RGBA'); a = im.split()[3]
  shd = Image.new('RGBA', im.size, (0, 0, 0, 0)); shd.putalpha(a.point(lambda v: int(v * .28)).filter(ImageFilter.GaussianBlur(18)))
  base.alpha_composite(shd, (10, 18)); base.alpha_composite(im); base.convert('RGB').save(OUT + out + '.jpg', quality=84)
  x, y0, w, h = [v * 1024 / 100 for v in area]; box = (int(x), int(y0), int(x + w), int(y0 + h))
  wb = Image.new('RGBA', im.size, (255, 255, 255, 255)); wb.alpha_composite(im); g = L(wb)  # przezroczyste tło = białe, nie czarne
  if shade:
    A = g[box[1]:box[3], box[0]:box[2]]; ref = np.percentile(A, 97); s = np.ones_like(g); s[box[1]:box[3], box[0]:box[2]] = np.clip(A / ref, 0, 1); save_shade(s, out)
  if gloss:
    A = g[box[1]:box[3], box[0]:box[2]]; med = np.median(A); al = np.zeros_like(g); al[box[1]:box[3], box[0]:box[2]] = np.clip((A - med) / max(1e-3, A.max() - med), 0, 1) * .6
    save_front(Image.new('RGB', im.size, (255, 255, 255)), al, out, 2)
  return [round(box[0]), round(box[1]), round(box[2]), round(box[3])]
print('plotno', studio('plotno', 'plotno', [18.5, 8.3, 54.8, 80.1], shade=True))
print('fotopanel', studio('fotopanel', 'fotopanel', [8, 20.6, 84, 58.8], gloss=True))
print('puzzle', studio('puzzle', 'puzzle', [8, 18.4, 84, 63.1], shade=True))
# poduszka (6.12) – prawdziwa scena z fałdami (Magnific 3zLZ8mqREY, maska SAM MBNpqRJDCm):
# shade = ciemne fałdy (multiply), hi = jasne grzbiety (screen), disp = mapa wysokości do wyginania zdjęcia
def fabric(src, msk, name, shrink=7, fold=2.6, bulge=1.0):
  im = Image.open(SRC + src).convert('RGB').resize((1024, 1024), Image.LANCZOS); im.save(OUT + name + '.jpg', quality=86)
  m = Image.open(SRC + msk).convert('L').resize((1024, 1024), Image.LANCZOS).point(lambda v: 255 if v > 128 else 0)
  m = m.filter(ImageFilter.MinFilter(shrink)).filter(ImageFilter.GaussianBlur(2))
  mk = Image.new('RGBA', m.size, (0, 0, 0, 255)); mk.putalpha(m); mk.save(OUT + name + '-mask.png', optimize=True)
  g = np.asarray(im.convert('L'), float); M = np.asarray(m, float) / 255 > .5
  ref = np.percentile(g[M], 97)
  # światło ogólne (duża skala) + fałdy (mała skala), fałdy wzmocnione
  gi = Image.fromarray(np.clip(np.where(M, g, ref), 0, 255).astype(np.uint8))
  low = np.asarray(gi.filter(ImageFilter.GaussianBlur(28)), float)
  fine = g - low
  light = np.clip(low / ref, 0, 1) ** 1.5
  sh = np.ones_like(g); sh[M] = np.clip(light[M] * (1 + fold * np.minimum(fine[M], 0) / ref), 0.25, 1); save_shade(sh, name)
  hi = np.zeros_like(g); hi[M] = np.clip(fold * np.maximum(fine[M], 0) / ref * 1.6, 0, 1)
  Image.fromarray((hi * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)).save(OUT + name + '-hi.jpg', quality=80)
  # mapa wysokości: wybrzuszenie poduszki (rozmyta maska) + fałdy
  bul = np.asarray(m.filter(ImageFilter.GaussianBlur(60)), float)
  d = np.clip(bul * 0.55 * bulge + (low + fine * 1.5 - ref) * 0.5 + 110, 0, 255)
  Image.fromarray(d.astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)).save(OUT + name + '-disp.jpg', quality=88)
  ys, xs = np.where(M); return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
print('poduszka', fabric('poduszka2.jpg', 'poduszka2_m.jpg', 'poduszka'))
