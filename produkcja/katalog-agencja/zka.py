#!/usr/bin/env python3
"""Ulotka A4 składana w Z (3 × 99 mm), dwustronna, do druku na Xerox C75 BEZ docinania:
białe marginesy (nic nie dochodzi do krawędzi arkusza), brak spadu.
Użycie: python3 zka.py OUTDIR [--branza restauracje|salony]  → OUTDIR/zka-<branza>.html
Render: node render-zka.mjs OUTDIR/zka-<branza>.html  → .pdf (2 strony A4 poziomo) + -strona-1/2.png
Strona 1 = zewnątrz: [tył | środek | OKŁADKA]; strona 2 = środek ulotki: [list | realizacje | cennik].
Druk: dwustronnie, „obracaj na krótszej krawędzi” (arkusz poziomy), papier 170–250 g, potem bigowanie/złożenie
w Z: lewy panel strony 2 zagina się do przodu na środkowy, prawy – do tyłu."""
import os, re, sys, html, io, segno

OUT = sys.argv[1]
BR = sys.argv[sys.argv.index('--branza') + 1] if '--branza' in sys.argv else 'restauracje'
HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.abspath(os.path.join(HERE, '..', '..', 'public', 'img'))
FONTS = os.environ.get('FONTS', '/tmp/kat/fonts')
TEL = '609 040 274'
M = 7      # margines od krawędzi arkusza (Xerox C75 nie drukuje ~4 mm)
F = 7      # odstęp treści od linii zgięcia

def esc(s): return html.escape(s, quote=True)

def qr_svg(data):
    q = segno.make(data, error='m'); b = io.BytesIO()
    q.save(b, kind='svg', scale=1, border=0, dark='#111', light=None, xmldecl=False, svgns=True)
    s = b.getvalue().decode(); w, h = q.symbol_size(scale=1, border=0)
    s = re.sub(r'<svg([^>]*?) width="\d+" height="\d+"', r'<svg\1', s, count=1)
    return s.replace('<svg ', f'<svg viewBox="0 0 {w} {h}" shape-rendering="crispEdges" style="width:100%;height:100%;display:block" ', 1)

T = {
 'restauracje': dict(
   who='szefa lub szefowej lokalu', what='dań',
   cover='Zdjęcia, rolki i druk <i>dla Waszego lokalu.</i>',
   cover_img='lunchtime-numery-komplet.jpg', cover_cap='Numery stolików z nadrukiem UV – restauracja LunchTime, Bytom',
   intro='Nazywam się Artur Dombrowski i prowadzę pracownię AiPrints.pl na Okrężnej w Chorzowie. Robię zdjęcia i rolki dla lokali, a potem drukuję z nich menu, plakaty i vouchery – u siebie, bez pośredników.',
   pts=['Przyjadę, kiedy Wam pasuje – przed otwarciem albo w spokojniejszej godzinie. Zajmie to ok. 45 minut.',
        'Zrobię zdjęcia 2–3 dań i krótką rolkę. Próbka kosztuje 89 zł netto, zdjęcia zostają u Was.',
        'Jeśli zamówicie potem sesję albo abonament, te 89 zł odliczę od ceny.'],
   sms='Dzien dobry, chcemy probke zdjec dan. Lokal: ',
   real=[('lunchtime-potykacz.jpg', 'Potykacz z drukiem UV – LunchTime, Bytom'),
         ('lunchtime-menu-gofry.jpg', 'Menu na drewnianej podstawce – LunchTime'),
         ('lunchtime-koszulka.jpg', 'Koszulki obsługi z imieniem i logo – LunchTime'),
         ('lunchtime-numer-stolika.jpg', 'Numer stolika z akrylu – LunchTime')],
   do=['Zdjęcia dań, wnętrza i zespołu – do menu, Google i aplikacji z dostawą',
       'Rolki pionowe z napisami na Instagram, Facebook i TikTok',
       'Prowadzenie profili: plan, publikacje, relacje, odpowiedzi',
       'Wizytówka Google – nowe zdjęcia i wpisy co tydzień',
       'Film o lokalu i ujęcia z drona',
       'Druk z tych samych zdjęć: menu, plakaty, vouchery, potykacze, numery stolików'],
 ),
 'salony': dict(
   who='właścicielki lub właściciela salonu', what='metamorfoz',
   cover='Zdjęcia, rolki i druk <i>dla Waszego salonu.</i>',
   cover_img='fototapeta-salon.jpg', cover_cap='Fototapeta na wymiar w salonie barberskim',
   intro='Nazywam się Artur Dombrowski i prowadzę pracownię AiPrints.pl na Okrężnej w Chorzowie. Robię zdjęcia i rolki dla salonów, a potem drukuję z nich cenniki, plakaty i karty podarunkowe – u siebie, bez pośredników.',
   pts=['Przyjadę, kiedy Wam pasuje – w spokojniejszej godzinie. Zajmie to ok. 45 minut.',
        'Zrobię zdjęcia 2–3 metamorfoz i krótką rolkę. Próbka kosztuje 89 zł netto, zdjęcia zostają u Was.',
        'Jeśli zamówicie potem sesję albo abonament, te 89 zł odliczę od ceny.'],
   sms='Dzien dobry, chcemy probke zdjec. Salon: ',
   real=[('fototapeta-salon.jpg', 'Fototapeta na wymiar – salon barberski'),
         ('tapeta-salon-luk.jpg', 'Grafika w podświetlanej wnęce – salon kosmetyczny'),
         ('przedszkole-witryna.jpg', 'Oklejona witryna – Chorzów'),
         ('rollup-festyn.jpg', 'Nasza pracownia przy Okrężnej')],
   do=['Zdjęcia efektów, wnętrza i zespołu – do Booksy, Google i na stronę',
       'Rolki pionowe z napisami na Instagram, Facebook i TikTok',
       'Prowadzenie profili: plan, publikacje, relacje, odpowiedzi',
       'Wizytówka Google – nowe zdjęcia i wpisy co tydzień',
       'Film o salonie i ujęcia z drona',
       'Druk z tych samych zdjęć: cenniki, plakaty, karty podarunkowe, fototapety'],
 )}[BR]

ONE = [('Próbka', '89 zł', '2–3 zdjęcia + rolka, odliczamy od sesji'), ('Sesja zdjęć + rolki', '690 zł', 'do 2 h, do 15 pozycji, 2 rolki'),
       ('Film o lokalu', '990 zł', 'film 60–90 s + 3 rolki'), ('Ujęcia z drona', '+290 zł', 'do sesji lub filmu')]
SUB = [('Start', '890', '1 wizyta · 8 postów + 4 rolki · IG i FB · druk w pakiecie', '#00AEEF'),
       ('Lokal na bieżąco', '1290', '2 wizyty · 12 postów + 8 rolek · + TikTok · druk do 250 zł', '#EC008C'),
       ('Premium', '1990', 'co tydzień · 16 postów + 12 rolek · + YouTube · druk do 500 zł · dron co kwartał', '#E0C200')]

logo = open(os.path.join(IMG, 'logo.svg')).read()
qr = qr_svg(f'SMSTO:{TEL.replace(" ", "")}:{T["sms"]}')
CMY = '<div class="cmy"><i style="background:#00AEEF"></i><i style="background:#EC008C"></i><i style="background:#FFE600"></i></div>'
im = lambda f, h, pos='50%': f'<div class="im" style="height:{h}mm;background-image:url(file://{IMG}/realizacje/{f});background-position:center {pos}"></div>'
pos = lambda f: '12%' if 'gofry' in f else '50%'

# ---------- strona 1: zewnątrz [tył | środek | okładka]
back = f'''
  <div class="k" style="color:#EC008C">Na początek</div>
  <h2>Próbka za 89 zł – <i>i od razu widzicie efekt.</i></h2>
  <ol class="pts">
    <li>Napiszcie SMS albo zadzwońcie – umówimy godzinę.</li>
    <li>Przyjeżdżam na ok. 45 minut: zdjęcia 2–3 {T["what"]} i krótka rolka.</li>
    <li>Zdjęcia zostają u Was. Zamówicie sesję lub abonament – odliczam 89 zł.</li>
  </ol>
  <div class="cta"><div class="q">{qr}</div><div><div class="ck">SMS albo telefon</div><div class="tel">{TEL}</div><div class="cs">Zeskanuj kod – SMS napisze się sam.</div></div></div>
  <div class="foot"><span class="sn">Artur Dombrowski</span><span>AiPrints.pl · ul. Okrężna 98B, 41-500 Chorzów<br>firmy@aiprints.pl · aiprints.pl/zdjecia-i-rolki-dla-lokali</span>
  <span class="area">Dojazd w cenie: Chorzów, Bytom, Świętochłowice, Siemianowice, Katowice</span></div>'''
mid = f'''
  <div class="k">Co robimy</div>
  <h2>Wszystko z jednej <i>pracowni.</i></h2>
  <ul class="do">{''.join(f"<li>{esc(x)}</li>" for x in T["do"])}</ul>
  <div class="k" style="margin-top:6mm">Sprzęt</div>
  <p class="small">Aparat Sony A7R V, kamera Sony ZV-E1, gimbal DJI Osmo, mikrofony DJI Mic 3, dron. W pracowni: HP Latex, druk UV, grawer laserowy, Xerox, Epson do zdjęć.</p>
  <div class="note">Dostęp do Waszych kont dajecie przez Meta Business Suite i Google – bez podawania haseł.</div>'''
cover = f'''
  <div class="logo">{logo}</div>
  <div class="k" style="margin-top:4mm">Do rąk {esc(T["who"])}</div>
  <div class="hand"><div class="hl">Byłem u Was dziś</div><div class="line"></div><div class="hl" style="margin-top:2mm">Dopisek:</div><div class="line"></div><div class="line"></div></div>
  <h1>{T["cover"]}</h1>
  <figure style="margin-top:4mm">{im(T["cover_img"], 52)}<figcaption>{esc(T["cover_cap"])}</figcaption></figure>'''

# ---------- strona 2: w środku [list | realizacje | cennik]
# portret Artura (Magnific z jego zdjęć, wybrany 7.12) – poza repo; env PORTRET=… nadpisuje
PORTRET = os.environ.get('PORTRET', '/mnt/project-files/katalog-agencja/portret/portret-B.jpg')
PORT = f'<div class="ph" style="background-image:url(file://{PORTRET})"></div>' if os.path.exists(PORTRET) else ''
letter = f'''
  <div class="k" style="color:#EC008C">Dzień dobry!</div>
  <h2>Byłem u Was – <i>zostawiam kilka słów.</i></h2>
  <p class="intro">{esc(T["intro"])}</p>
  <ol class="pts">{''.join(f"<li>{esc(x)}</li>" for x in T["pts"])}</ol>
  <p class="intro">Bez umowy na rok – abonament przedłuża się z miesiąca na miesiąc. Reklamy płatne to osobny budżet, tylko jeśli chcecie.</p>
  <div class="sig2">{PORT}<div><span class="sn">Artur Dombrowski</span><span>{TEL}</span></div></div>'''
real = f'''
  <div class="k">Prawdziwe realizacje</div>
  <h2>Wszystko robimy <i>u siebie.</i></h2>
  <div class="grid">{''.join(f'<figure>{im(f, 54, pos(f))}<figcaption>{esc(c)}</figcaption></figure>' for f, c in T["real"])}</div>'''
price = f'''
  <div class="k">Cennik (netto)</div>
  <h2>Jednorazowo <i>albo co miesiąc.</i></h2>
  <div class="one">{''.join(f'<div class="row{" hl" if i == 0 else ""}"><div><b>{esc(a)}</b><span>{esc(c)}</span></div><div class="p">{esc(b)}</div></div>' for i, (a, b, c) in enumerate(ONE))}</div>
  <div class="k" style="margin-top:4.5mm">Abonament miesięczny</div>
  <div class="subs">{''.join(f'<div class="sub" style="border-color:{col}"><div class="sn2">{esc(n)}</div><div class="sp">{p} <small>zł / mies.</small></div><div class="sd">{esc(d)}</div></div>' for n, p, d, col in SUB)}</div>
  <p class="small" style="margin-top:2.5mm">Umowa z miesiąca na miesiąc. Prawa do zdjęć zostają u Was.</p>'''

PW, PH = 297, 210
doc = f'''<!doctype html><html lang="pl"><head><meta charset="utf-8"><style>
@font-face{{font-family:IS;src:url(file://{FONTS}/InstrumentSerif-Regular.ttf)}}
@font-face{{font-family:IS;font-style:italic;src:url(file://{FONTS}/InstrumentSerif-Italic.ttf)}}
@font-face{{font-family:IT;font-weight:100 900;src:url(file://{FONTS}/InterTight.ttf)}}
@page{{size:{PW}mm {PH}mm;margin:0}}
*{{box-sizing:border-box;margin:0;padding:0}}html,body{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
body{{font-family:IT,sans-serif;color:#141414;font-size:8.4pt;line-height:1.38}}
.pg{{width:{PW}mm;height:{PH}mm;position:relative;overflow:hidden;page-break-after:always;background:#fff;display:flex}}
.pn{{width:99mm;height:{PH}mm;position:relative}}
.in{{position:absolute;top:{M + 3}mm;bottom:{M + 6}mm}}
.pn.l .in{{left:{M + 1}mm;right:{F}mm}}.pn.m .in{{left:{F}mm;right:{F}mm}}.pn.r .in{{left:{F}mm;right:{M + 1}mm}}
.bar{{position:absolute;bottom:{M}mm;height:2mm;display:flex}}.pn.l .bar{{left:{M + 1}mm;right:{F}mm}}.pn.m .bar{{left:{F}mm;right:{F}mm}}.pn.r .bar{{left:{F}mm;right:{M + 1}mm}}
.bar i{{flex:1}}
.logo svg{{width:32mm;height:auto;display:block}}
.k{{font-size:6.4pt;letter-spacing:.15em;text-transform:uppercase;font-weight:650;color:#7a746a}}
h1{{font-family:IS;font-weight:400;font-size:24pt;line-height:1.02;margin-top:5mm}}
h2{{font-family:IS;font-weight:400;font-size:17pt;line-height:1.05;margin-top:1mm}}
h1 i,h2 i{{font-style:italic;color:#EC008C}}
.hand{{margin-top:3mm;background:#FBF8F1;border-left:1.2mm solid #FFE600;padding:2.4mm 3.2mm 3mm}}
.hl{{font-size:6.5pt;color:#8a847a}}.line{{border-bottom:.3mm solid #cfc8bb;height:6.2mm}}
.intro{{margin-top:3mm;color:#3b3833}}.small{{font-size:7.4pt;color:#4a463f;margin-top:1.5mm}}
.pts{{margin-top:3.5mm;list-style:none;counter-reset:n}}
.pts li{{position:relative;padding-left:6.5mm;margin-bottom:2mm}}
.pts li:before{{counter-increment:n;content:counter(n);position:absolute;left:0;top:.2mm;width:4.4mm;height:4.4mm;border-radius:50%;background:#111;color:#fff;font-size:6.4pt;font-weight:700;display:flex;align-items:center;justify-content:center}}
.do{{margin-top:3.5mm;list-style:none}}.do li{{position:relative;padding-left:5mm;margin-bottom:2.2mm}}
.do li:before{{content:"✓";position:absolute;left:0;font-weight:800;color:#00a2de}}
.note{{margin-top:5mm;background:#F3F7FA;border-radius:1.6mm;padding:3mm;font-size:7.6pt}}
.im{{border-radius:1.6mm;background-size:cover;background-color:#eee}}
figcaption{{font-size:6.5pt;color:#5a554d;margin-top:1mm;line-height:1.3}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:3mm;margin-top:4mm}}
.cta{{margin-top:5mm;display:grid;grid-template-columns:24mm 1fr;gap:3.5mm;align-items:center;background:#111;color:#fff;border-radius:2mm;padding:3.2mm}}
.cta .q{{background:#fff;padding:1.3mm;border-radius:1mm;aspect-ratio:1}}
.ck{{font-size:7pt;color:#e6e0d6}}.tel{{font-size:17pt;font-weight:800;line-height:1.15}}.cs{{font-size:6.2pt;color:#bdb6aa}}
.foot{{position:absolute;left:0;right:0;bottom:2mm;font-size:6.8pt;color:#6a645a;line-height:1.4}}.foot span{{display:block}}
.sn{{font-family:IS;font-style:italic;font-size:15pt;color:#141414}}.area{{margin-top:1.5mm;color:#141414;font-weight:600}}
.sig2{{position:absolute;left:0;bottom:2mm;font-size:8pt;font-weight:700;display:flex;align-items:center;gap:3.5mm}}.sig2 .ph{{width:28mm;height:35mm;border-radius:2mm;background-size:cover;background-position:center 30%}}.sig2 span{{display:block}}
.one{{margin-top:3mm}}.row{{display:flex;justify-content:space-between;align-items:center;gap:2mm;border-bottom:.25mm solid #e4ded3;padding:1.7mm 0}}
.row b{{display:block;font-size:8.6pt}}.row span{{display:block;font-size:6.6pt;color:#6a645a}}.row .p{{font-size:11pt;font-weight:800;white-space:nowrap}}
.row.hl{{color:#141414;background:#FFE600;border-radius:1.4mm;padding:1.7mm 2mm;border:none}}
.subs{{margin-top:2mm;display:grid;gap:2mm}}.sub{{border:.5mm solid;border-radius:1.8mm;padding:2mm 2.6mm}}
.sn2{{font-weight:750;font-size:8.6pt}}.sp{{font-size:15pt;font-weight:800;line-height:1.1}}.sp small{{font-size:7pt;font-weight:600;color:#6a645a}}.sd{{font-size:6.8pt;color:#4a463f}}
</style></head><body>
<section class="pg"><div class="pn l"><div class="in">{back}</div><div class="bar">{CMY[17:-6]}</div></div><div class="pn m"><div class="in">{mid}</div><div class="bar">{CMY[17:-6]}</div></div><div class="pn r"><div class="in">{cover}</div><div class="bar">{CMY[17:-6]}</div></div></section>
<section class="pg"><div class="pn l"><div class="in">{letter}</div><div class="bar">{CMY[17:-6]}</div></div><div class="pn m"><div class="in">{real}</div><div class="bar">{CMY[17:-6]}</div></div><div class="pn r"><div class="in">{price}</div><div class="bar">{CMY[17:-6]}</div></div></section>
</body></html>'''
os.makedirs(OUT, exist_ok=True)
fn = os.path.join(OUT, f'zka-{BR}.html'); open(fn, 'w').write(doc); print(fn)
