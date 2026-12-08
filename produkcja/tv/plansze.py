#!/usr/bin/env python3
"""Plansze produktów 16:9 (3840×2160) na TV w pracowni (iiyama LH5541UHS, Google TV + aplikacja signage).
Użycie: python3 produkcja/tv/plansze.py <out_dir> [slug ...]   (bez slugów = lista z lista.json)
Zdjęcie, nazwa, cena (z src/data/catalog.json, cena regularna), logo i QR składane programowo -> HTML -> PNG (Playwright, render.mjs).
"""
import json, sys, os, base64, io, subprocess, html
import segno
from PIL import Image, ImageStat, ImageChops, ImageFilter, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
HERE = os.path.dirname(os.path.abspath(__file__))
cat = json.load(open(os.path.join(ROOT, 'src/data/catalog.json')))
P = {p['slug']: p for p in cat['products']}
CATS = {c['slug']: c['name'] for c in cat['cats']} if isinstance(cat['cats'], list) else {}
LISTA = json.load(open(os.path.join(HERE, 'lista.json')))
FONT = os.path.join(ROOT, 'node_modules/@fontsource-variable/inter-tight/files')

TVIMG = os.environ.get('TVIMG', '')  # katalog z packshotami z koparki (<slug>.png), mają pierwszeństwo

def tvimg(slug):
    f = os.path.join(TVIMG, slug + '.png') if TVIMG else ''
    return os.path.relpath(f, os.path.join(ROOT, 'public')) if f and os.path.exists(f) else None

def b64(path):
    return base64.b64encode(open(path, 'rb').read()).decode()

def edge_color(im):
    w, h = im.size
    strips = [im.crop((0, 0, w, 8)), im.crop((0, h-8, w, h)), im.crop((0, 0, 8, h)), im.crop((w-8, 0, w, h))]
    cs = [ImageStat.Stat(s).median for s in strips]
    return tuple(int(sum(c[i] for c in cs) / 4) for i in range(3))

ZW, ZH = 2520, 2160
MOTYW = os.environ.get('MOTYW', 'jasny')  # jasny | ciemny | pomarancz
TH = {'jasny': dict(bg='#ffffff', fg='#111111', mut='#5a5a5a', lab='#E85D24', logo='logo.svg', qrb='#f1f1f1'),
      'ciemny': dict(bg='#0b0b0b', fg='#ffffff', mut='#bdbdbd', lab='#E85D24', logo='logo-white.svg', qrb='#ffffff'),
      'pomarancz': dict(bg='#E85D24', fg='#ffffff', mut='#ffe3d6', lab='#ffffff', logo='logo-white.svg', qrb='#ffffff')}[MOTYW]

def zone(im, bg, cfg):
    # kadr na produkt: produkt ma zajmować ~fill wysokości strefy zdjęcia (auto bbox względem koloru tła)
    w, h = im.size
    diff = ImageChops.difference(im, Image.new('RGB', im.size, bg)).convert('L').point(lambda v: 255 if v > 28 else 0)
    diff = diff.filter(ImageFilter.MedianFilter(7))
    bb = diff.getbbox() or (0, 0, w, h)
    if cfg.get('bbox'): bb = cfg['bbox']
    bw, bh = bb[2]-bb[0], bb[3]-bb[1]
    fill = cfg.get('fill', 0.94) * float(os.environ.get('FILLK', 1))
    k = min(ZH*fill/bh, ZW*0.96/bw, cfg.get('maxk', 5.0))
    k = max(k, min(ZW/w, ZH/h))  # nie mniej niż całe zdjęcie w strefie
    sw, sh = int(w*k), int(h*k)
    big = im.resize((sw, sh), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
    cx, cy = (bb[0]+bb[2])/2*k, (bb[1]+bb[3])/2*k
    ox, oy = int(ZW/2-cx), int(ZH/2-cy)
    # zostaw produkt w środku, ale nie przesuwaj obrazu dalej niż trzeba
    ox = min(max(ox, ZW-sw), 0) if sw >= ZW else (ZW-sw)//2
    oy = min(max(oy, ZH-sh), 0) if sh >= ZH else (ZH-sh)//2
    m = Image.new('L', (sw, sh), 255); d = ImageDraw.Draw(m)
    f = int(min(sw, sh)*0.07)
    for i in range(f):
        a = int(255*i/f); d.rectangle((i, i, sw-1-i, sh-1-i), outline=a)
    Z = Image.new('RGB', (ZW, ZH), bg); Z.paste(big, (ox, oy), m)
    b = io.BytesIO(); Z.save(b, 'JPEG', quality=92); return base64.b64encode(b.getvalue()).decode()

def fmt_price(v):
    s = f"{v:,.2f}".replace(',', ' ').replace('.', ',')
    return s[:-3] if s.endswith(',00') else s

def slide(slug, cfg):
    p = P[slug]
    best = next((x for x in (p.get('gallery') or []) if x.endswith('-f1.jpg')), None)
    img = os.path.join(ROOT, 'public', cfg.get('img') or tvimg(slug) or best or p['img'])
    im = Image.open(img).convert('RGB')
    bg = edge_color(im)
    dark = sum(bg) / 3 < 110
    name = cfg.get('name') or p['name'].split(' – ')[0]
    sub = cfg.get('sub', '')
    od = 'od ' if (p.get('priceText') or '').startswith('od') or cfg.get('od') else ''
    price = fmt_price(cfg.get('price') or p['price'])
    url = f"https://aiprints.pl/{slug}?utm_source=tv&utm_medium=qr&utm_campaign=pracownia"
    buf = io.BytesIO(); segno.make(url, error='m').save(buf, kind='png', scale=12, border=0)
    qr = f'<img src="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}" style="width:100%;height:100%;image-rendering:pixelated">'
    zimg = zone(im, bg, cfg)
    label = cfg.get('label') or CATS.get(p['cat'], '')
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:IT;font-weight:100 900;src:url(data:font/woff2;base64,{b64(FONT+'/inter-tight-latin-ext-wght-normal.woff2')}) format('woff2');unicode-range:U+0100-02BA,U+1E00-1EFF}}
@font-face{{font-family:IT;font-weight:100 900;src:url(data:font/woff2;base64,{b64(FONT+'/inter-tight-latin-wght-normal.woff2')}) format('woff2')}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:3840px;height:2160px;overflow:hidden;font-family:IT,sans-serif;background:{TH['bg']};color:{TH['fg']};position:relative}}
.ph{{position:absolute;left:0;top:0;width:{ZW}px;height:2160px;background:rgb{bg};overflow:hidden}}
.ph img{{display:block;width:{ZW}px;height:2160px}}
.pn{{position:absolute;left:{ZW}px;top:0;width:{3840-ZW}px;height:2160px;padding:140px 120px 160px 130px;background:{TH['bg']};color:{TH['fg']};display:flex;flex-direction:column}}
.logo{{width:620px}}
.lab{{margin-top:170px;font-size:58px;white-space:nowrap;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:{TH['lab']}}}
.nm{{margin-top:34px;font-size:{cfg.get('fs',128)}px;line-height:1.02;font-weight:800;letter-spacing:-.02em;text-wrap:balance}}
.sub{{margin-top:34px;font-size:66px;line-height:1.15;color:{TH['mut']};font-weight:500;text-wrap:balance}}
.pr{{margin-top:auto;display:flex;align-items:baseline;gap:30px}}
.pr .od{{font-size:96px;font-weight:600;color:{TH['mut']}}}
.pr .v{{font-size:290px;font-weight:900;letter-spacing:-.04em;line-height:.9}}
.pr .zl{{font-size:150px;font-weight:800}}
.qrrow{{margin-top:110px;display:flex;align-items:center;gap:60px}}
.qr{{width:440px;height:440px;background:#fff;border:6px solid {TH['qrb']};padding:34px;border-radius:24px;flex:none}}
.qt b{{display:block;font-size:84px;font-weight:800;line-height:1.05}}
.qt span{{display:block;margin-top:22px;font-size:60px;color:{TH['mut']};font-weight:500}}
.cmy{{position:absolute;left:0;right:0;bottom:0;height:34px;display:flex}}
.cmy i{{flex:1}}
</style></head><body>
<div class="ph"><img src="data:image/jpeg;base64,{zimg}"></div>
<div class="pn">
 <img class="logo" src="data:image/svg+xml;base64,{b64(os.path.join(ROOT,'public/img/'+TH['logo']))}">
 <div class="lab">{html.escape(label)}</div>
 <div class="nm">{html.escape(name)}</div>
 {f'<div class="sub">{html.escape(sub)}</div>' if sub else ''}
 <div class="pr">{f'<span class="od">{od.strip()}</span>' if od else ''}<span class="v">{price}</span><span class="zl">zł</span></div>
 <div class="qrrow"><div class="qr">{qr}</div><div class="qt"><b>Zeskanuj<br>i zamów</b><span>aiprints.pl</span></div></div>
</div>
<script>
// dopasowanie: kategoria w 1 linii, nazwa maleje, aż cały panel (z QR) się mieści
(async()=>{{await document.fonts.ready;const pn=document.querySelector('.pn'),lb=document.querySelector('.lab'),nm=document.querySelector('.nm'),sb=document.querySelector('.sub');
let f=58;while(lb.scrollWidth>lb.clientWidth&&f>36){{f-=2;lb.style.fontSize=f+'px'}}
let n=parseFloat(getComputedStyle(nm).fontSize);const over=()=>pn.scrollHeight>pn.clientHeight+1;
while(over()&&n>72){{n-=4;nm.style.fontSize=n+'px'}}
if(over()&&sb)sb.remove();
document.body.dataset.ok=over()?'0':'1'}})();
</script>
<div class="cmy"><i style="background:#00AEEF"></i><i style="background:#EC008C"></i><i style="background:#FFF200"></i><i style="background:#E85D24"></i></div>
</body></html>"""

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    # bez slugów: lista.json + wszystkie produkty, które mają packshot z koparki (-f1 albo TVIMG)
    slugs = sys.argv[2:] or list(dict.fromkeys(list(LISTA) + [s for s, p in P.items() if not p.get('hidden') and (
        tvimg(s) or any(x.endswith('-f1.jpg') for x in (p.get('gallery') or [])))]))
    htmls = []
    for i, s in enumerate(slugs, 1):
        f = os.path.join(out, f"{i:03d}-{s}.html")
        open(f, 'w').write(slide(s, LISTA.get(s, {})))
        htmls.append(f)
    subprocess.run(['node', os.path.join(HERE, 'render.mjs'), *htmls], check=True)
    for f in htmls: os.remove(f)
