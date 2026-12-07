#!/usr/bin/env python3
"""Kartka „list do szefa” do zostawienia w lokalu, gdy szefa nie ma.
Użycie: python3 list.py a5|dl OUTDIR [--branza restauracje|salony]
  a5 – A5 dwustronna (148×210), przód: list + miejsce na odręczny dopisek, tył: prawdziwe realizacje
  dl – karta DL (99×210), to samo krócej
Render: node render2.mjs OUTDIR/list-<fmt>.html <szer_mm> <wys_mm>"""
import os, re, sys, html, io, segno

FMT = sys.argv[1]; OUT = sys.argv[2]
BR = sys.argv[sys.argv.index('--branza') + 1] if '--branza' in sys.argv else 'restauracje'
HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.abspath(os.path.join(HERE, '..', '..', 'public', 'img'))
FONTS = os.environ.get('FONTS', '/tmp/kat/fonts')
TEL = '609 040 274'
W, H = (148, 210) if FMT == 'a5' else (99, 210)
B = 3  # spad

def esc(s): return html.escape(s, quote=True)

def qr_svg(data):
    q = segno.make(data, error='m'); b = io.BytesIO()
    q.save(b, kind='svg', scale=1, border=0, dark='#111', light=None, xmldecl=False, svgns=True)
    s = b.getvalue().decode(); w, h = q.symbol_size(scale=1, border=0)
    s = re.sub(r'<svg([^>]*?) width="\d+" height="\d+"', r'<svg\1', s, count=1)
    return s.replace('<svg ', f'<svg viewBox="0 0 {w} {h}" shape-rendering="crispEdges" style="width:100%;height:100%;display:block" ', 1)

T = {
 'restauracje': dict(
   who='szefa lub szefowej lokalu',
   head='Zdjęcia 2–3 dań i krótka rolka <i>za 89 zł na próbę.</i>',
   head_dl='Zdjęcia 2–3 dań <i>i rolka – za 89 zł.</i>',
   intro='Nazywam się Artur Dombrowski i prowadzę pracownię AiPrints.pl na Okrężnej w Chorzowie. Robię zdjęcia i rolki dla lokali, a potem drukuję z nich menu, plakaty i vouchery – u siebie, bez pośredników.',
   pts=['Przyjadę, kiedy Wam pasuje – przed otwarciem albo w spokojniejszej godzinie. Zajmie to ok. 45 minut.',
        'Próbka kosztuje 89 zł netto. Zdjęcia i rolka zostają u Was, nawet jeśli nic więcej nie zamówicie.',
        'Jeśli zamówicie potem sesję albo abonament, te 89 zł odliczę od ceny.'],
   pts_dl=['ok. 45 minut, w dogodnej godzinie', '89 zł netto, zdjęcia zostają u Was', '89 zł odliczam od sesji lub abonamentu'],
   sms='Dzien dobry, chcemy probke zdjec dan. Lokal: ',
   bk='Zdjęć Waszych dań jeszcze tu nie ma',
 ),
 'salony': dict(
   who='właścicielki lub właściciela salonu',
   head='Zdjęcia 2–3 metamorfoz i krótka rolka <i>za 89 zł na próbę.</i>',
   head_dl='Zdjęcia efektów <i>i rolka – za 89 zł.</i>',
   intro='Nazywam się Artur Dombrowski i prowadzę pracownię AiPrints.pl na Okrężnej w Chorzowie. Robię zdjęcia i rolki dla salonów, a potem drukuję z nich cenniki, plakaty i karty podarunkowe – u siebie, bez pośredników.',
   pts=['Przyjadę, kiedy Wam pasuje – w spokojniejszej godzinie. Zajmie to ok. 45 minut.',
        'Próbka kosztuje 89 zł netto. Zdjęcia i rolka zostają u Was, nawet jeśli nic więcej nie zamówicie.',
        'Jeśli zamówicie potem sesję albo abonament, te 89 zł odliczę od ceny.'],
   pts_dl=['ok. 45 minut, w dogodnej godzinie', '89 zł netto, zdjęcia zostają u Was', '89 zł odliczam od sesji lub abonamentu'],
   sms='Dzien dobry, chcemy probke zdjec. Salon: ',
   bk='Zdjęć Waszych metamorfoz jeszcze tu nie ma',
 )}[BR]

REAL_GASTRO = [('lunchtime-potykacz.jpg', 'Potykacz „Pizza – zadzwoń i zamów” – restauracja LunchTime, Bytom'),
               ('lunchtime-numery-komplet.jpg', 'Numery stolików z akrylu z nadrukiem UV – LunchTime'),
               ('lunchtime-menu-gofry.jpg', 'Menu z nadrukiem UV na drewnianej podstawce – LunchTime'),
               ('lunchtime-koszulka.jpg', 'Koszulki obsługi z imieniem i logo – LunchTime')]
REAL = [('rollup-festyn.jpg', 'Nasza pracownia przy Okrężnej – roll-up prosto z drukarki'),
        ('przedszkole-witryna.jpg', 'Oklejona witryna przedszkola w Chorzowie'),
        ('fototapeta-salon.jpg', 'Fototapeta na wymiar w salonie barberskim'),
        ('tapeta-salon-luk.jpg', 'Grafika w podświetlanej wnęce – salon kosmetyczny')]

if BR == 'restauracje': REAL = REAL_GASTRO  # realizacje LunchTime (zgoda lokalu 6.12)
logo = open(os.path.join(IMG, 'logo.svg')).read()
qr = qr_svg(f'SMSTO:{TEL.replace(" ", "")}:{T["sms"]}')
CMY = '<div class="cmy"><i style="background:#00AEEF"></i><i style="background:#EC008C"></i><i style="background:#FFE600"></i></div>'
# portret Artura (Magnific z jego zdjęć, wybrany 7.12) – poza repo; env PORTRET=… nadpisuje
PORTRET = os.environ.get('PORTRET', '/mnt/project-files/katalog-agencja/portret/portret-B.jpg')
PORT = f'<div class="ph" style="background-image:url(file://{PORTRET})"></div>' if os.path.exists(PORTRET) else ''
lines = lambda n: ''.join('<div class="line"></div>' for _ in range(n))

if FMT == 'a5':
    front = f'''
  <div class="hd"><div class="logo">{logo}</div><div class="k">Do rąk {esc(T["who"])}</div></div>
  <div class="hand"><div class="hl">Byłem u Was dziś</div><div class="line short"></div><div class="hl" style="margin-top:2.4mm">Dopisek:</div>{lines(2)}</div>
  <h1>{T["head"]}</h1>
  <p class="intro">{esc(T["intro"])}</p>
  <ol class="pts">{''.join(f"<li>{esc(x)}</li>" for x in T["pts"])}</ol>
  <div class="cta"><div class="q">{qr}</div><div><div class="ck">Wystarczy SMS albo telefon – umówimy termin</div><div class="tel">{TEL}</div>
    <div class="cs">Zeskanuj kod – SMS do mnie napisze się sam.</div></div></div>
  <div class="sig sp">{PORT}<div><span class="sn">Artur Dombrowski</span><span>AiPrints.pl · ul. Okrężna 98B, Chorzów · firmy@aiprints.pl</span></div></div>'''
    back = f'''
  <div class="k" style="color:#EC008C">Kim jestem</div>
  <h2>Pracownia druku w Chorzowie – <i>wszystko robimy u siebie.</i></h2>
  <p class="intro">Drukarki wielkoformatowe, druk UV, grawer laserowy, aparat i światło. Kilka prawdziwych realizacji:</p>
  <div class="grid">{''.join(f'<figure><div class="im" style="background-image:url(file://{IMG}/realizacje/{f});background-position:center {'12%' if 'gofry' in f else '50%'}"></div><figcaption>{esc(c)}</figcaption></figure>' for f, c in REAL)}</div>
  <div class="bk"><div><b>{esc(T["bk"])}</b> – pierwsze zrobimy razem.</div><div class="tel2">{TEL}</div></div>'''
else:
    front = f'''
  <div class="logo">{logo}</div>
  <div class="k" style="margin-top:4mm">Do rąk {esc(T["who"])}</div>
  <div class="hand"><div class="hl">Byłem u Was dziś</div><div class="line short"></div><div class="hl" style="margin-top:2mm">Dopisek:</div>{lines(2)}</div>
  <h1>{T["head_dl"]}</h1>
  <p class="intro">Artur Dombrowski, pracownia AiPrints.pl na Okrężnej w Chorzowie. Zdjęcia i rolki dla lokali – i druk z nich: menu, plakaty, vouchery.</p>
  <ul class="pts">{''.join(f"<li>{esc(x)}</li>" for x in T["pts_dl"])}</ul>
  <div class="cta"><div class="q">{qr}</div><div><div class="ck">SMS albo telefon</div><div class="tel">{TEL}</div><div class="cs">Zeskanuj – SMS napisze się sam.</div></div></div>
  <div class="sig sp">{PORT}<div><span class="sn">Artur Dombrowski</span><span>AiPrints.pl · ul. Okrężna 98B, Chorzów</span></div></div>'''
    back = f'''
  <div class="k" style="color:#EC008C">Prawdziwe realizacje</div>
  <h2>Wszystko robimy <i>u siebie.</i></h2>
  {''.join(f'<figure><div class="im" style="background-image:url(file://{IMG}/realizacje/{f});background-position:center {'12%' if 'gofry' in f else '50%'}"></div><figcaption>{esc(c)}</figcaption></figure>' for f, c in REAL[:3])}
  <div class="sig"><span class="sn">AiPrints.pl</span><span>ul. Okrężna 98B, Chorzów<br>firmy@aiprints.pl · aiprints.pl</span></div>'''

PW, PH = W + 2 * B, H + 2 * B
small = FMT == 'dl'
doc = f'''<!doctype html><html lang="pl"><head><meta charset="utf-8"><style>
@font-face{{font-family:IS;src:url(file://{FONTS}/InstrumentSerif-Regular.ttf)}}
@font-face{{font-family:IS;font-style:italic;src:url(file://{FONTS}/InstrumentSerif-Italic.ttf)}}
@font-face{{font-family:IT;font-weight:100 900;src:url(file://{FONTS}/InterTight.ttf)}}
@page{{size:{PW}mm {PH}mm;margin:0}}
*{{box-sizing:border-box;margin:0;padding:0}}html,body{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
body{{font-family:IT,sans-serif;color:#141414;font-size:{8.2 if small else 9}pt;line-height:1.4}}
.pg{{width:{PW}mm;height:{PH}mm;position:relative;overflow:hidden;page-break-after:always;background:#fff}}
.in{{position:absolute;left:{B+8 if small else B+11}mm;right:{B+8 if small else B+11}mm;top:{B+10}mm;bottom:{B+10}mm}}
.bar{{position:absolute;left:0;right:0;bottom:0}}.cmy{{display:flex;height:{B+3}mm}}.cmy i{{flex:1}}
.hd{{display:flex;justify-content:space-between;align-items:center}}
.logo svg{{width:{30 if small else 30}mm;height:auto;display:block}}
.k{{font-size:6.4pt;letter-spacing:.15em;text-transform:uppercase;font-weight:600;color:#7a746a}}
.hand{{margin-top:{5 if small else 6}mm;background:#FBF8F1;border-left:1.2mm solid #FFE600;padding:2.6mm 3.5mm 3.2mm}}
.hl{{font-size:6.6pt;color:#8a847a;letter-spacing:.04em}}
.line{{border-bottom:.3mm solid #cfc8bb;height:{6 if small else 6.5}mm}}.line.short{{width:100%}}
h1{{font-family:IS;font-weight:400;font-size:{19 if small else 25}pt;line-height:1.02;margin-top:{5 if small else 6}mm;letter-spacing:-.005em}}
h1 i,h2 i{{font-style:italic;color:#EC008C}}
h2{{font-family:IS;font-weight:400;font-size:{17 if small else 21}pt;line-height:1.05;margin-top:1mm}}
.intro{{margin-top:3mm;color:#3b3833}}
.pts{{margin-top:3.5mm;padding-left:0;list-style:none;counter-reset:n}}
.pts li{{position:relative;padding-left:{5 if small else 6.5}mm;margin-bottom:1.8mm}}
ol.pts li:before{{counter-increment:n;content:counter(n);position:absolute;left:0;top:.2mm;width:4.4mm;height:4.4mm;border-radius:50%;background:#111;color:#fff;font-size:6.4pt;font-weight:700;display:flex;align-items:center;justify-content:center}}
ul.pts li:before{{content:"✓";position:absolute;left:0;font-weight:800;color:#00a2de}}
.cta{{margin-top:{4 if small else 5}mm;display:grid;grid-template-columns:{22 if small else 25}mm 1fr;gap:4mm;align-items:center;background:#111;color:#fff;border-radius:2mm;padding:3.5mm}}
.cta .q{{background:#fff;padding:1.4mm;border-radius:1mm;aspect-ratio:1}}
.ck{{font-size:{6.6 if small else 7.4}pt;color:#e6e0d6}}.tel{{font-size:{15 if small else 20}pt;font-weight:800;letter-spacing:.01em;line-height:1.15}}.cs{{font-size:6.2pt;color:#bdb6aa}}
.sig{{position:absolute;left:0;right:0;bottom:0;font-size:6.8pt;color:#7a746a;line-height:1.35}}.sig span{{display:block}}.sig.sp{{display:flex;align-items:flex-end;gap:3mm}}.sig .ph{{flex:none;width:15mm;height:19mm;border-radius:1.5mm;background-size:cover;background-position:center 30%}}.sig .sn{{font-family:IS;font-style:italic;font-size:15pt;color:#141414}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:3.5mm;margin-top:4mm}}
figure .im{{height:{45 if small else 52}mm;border-radius:1.6mm;background-size:cover;background-position:center}}
figure{{margin-top:{3 if small else 0}mm}}figcaption{{font-size:6.6pt;color:#5a554d;margin-top:1mm;line-height:1.3}}
.bk{{position:absolute;left:0;right:0;bottom:0;background:#FFE600;border-radius:2mm;padding:3.5mm 4mm;display:flex;justify-content:space-between;align-items:center;gap:4mm;font-size:8.2pt}}
.tel2{{font-size:14pt;font-weight:800;white-space:nowrap}}
</style></head><body>
<section class="pg"><div class="in">{front}</div><div class="bar">{CMY}</div></section>
<section class="pg"><div class="in">{back}</div><div class="bar">{CMY}</div></section>
</body></html>'''
os.makedirs(OUT, exist_ok=True)
fn = os.path.join(OUT, f'list-{FMT}-{BR}.html'); open(fn, 'w').write(doc); print(fn)
