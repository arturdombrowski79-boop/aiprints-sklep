#!/usr/bin/env python3
"""Cennik do powieszenia w pracowni (A3 pionowo, skaluje się na A4).
Ceny z src/data/catalog.json (te same co w sklepie). Uruchom: python3 cennik.py out.pdf"""
import json, sys, base64, pathlib, segno
from playwright.sync_api import sync_playwright

R = pathlib.Path(__file__).resolve().parents[2]
cat = {p['slug']: p for p in json.load(open(R / 'src/data/catalog.json'))['products']}
T = lambda s: {t['k']: t['p'] for t in cat[s]['tiers']}
d, o, pw = T('druk-cyfrowy-arkusz'), T('odbitki-drylab'), T('powiekszenia-zdjec')
dok = cat['zdjecia-do-dokumentow']['price']

def zl(v):
    s = f"{v:.2f}".replace('.', ',')
    return (s[:-3] if s.endswith(',00') else s) + ' zł'

two = lambda v: zl(round(v * 1.6, 2))
druk = [
    ('A4', zl(d['Czarno-biały A4']), two(d['Czarno-biały A4']), zl(d['Kolor A4']), two(d['Kolor A4'])),
    ('A3', zl(d['Czarno-biały A3']), two(d['Czarno-biały A3']), zl(d['Kolor A3']), two(d['Kolor A3'])),
    ('SRA3 (32×45)', zl(d['Czarno-biały SRA3']), two(d['Czarno-biały SRA3']), zl(d['Kolor SRA3']), two(d['Kolor SRA3'])),
]
karton = [('A4', zl(d['Kolor A4 karton 200–300 g'])), ('A3', zl(d['Kolor A3 karton 200–300 g'])), ('SRA3', zl(d['Kolor SRA3 karton 200–300 g']))]
zdj = [(k.replace('×', ' × '), zl(v)) for k, v in o.items()]
pow_ = [(k.replace('×', ' × '), zl(v)) for k, v in pw.items() if k in ('30×40', '40×60', '50×70', '60×90', '70×100')]

logo = base64.b64encode((R / 'public/img/logo.svg').read_bytes()).decode()
qr = segno.make('https://aiprints.pl/cennik?utm_source=pracownia&utm_medium=qr&utm_campaign=cennik', error='m').svg_inline(scale=6, dark='#111', border=0)

rows = lambda rs: ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rs)
html = f"""<!doctype html><html lang=pl><meta charset=utf-8><style>
@page {{ size: 297mm 420mm; margin: 0 }}
* {{ box-sizing: border-box; margin: 0 }}
body {{ width: 297mm; height: 420mm; font-family: Inter, sans-serif; color: #111; padding: 18mm 18mm 14mm; position: relative }}
.bar {{ position: absolute; left: 0; right: 0; height: 6mm; display: flex }} .bar i {{ flex: 1 }}
.top {{ top: 0 }} .bot {{ bottom: 0 }}
header {{ display: flex; justify-content: space-between; align-items: flex-end; margin-bottom: 9mm }}
header img {{ height: 20mm }}
h1 {{ font-size: 21mm; font-weight: 800; letter-spacing: -.5mm; line-height: 1 }}
h1 small {{ display: block; font-size: 6mm; font-weight: 500; letter-spacing: 0; color: #555; margin-top: 2mm }}
h2 {{ font-size: 9mm; font-weight: 800; margin: 9mm 0 3mm; display: flex; align-items: center; gap: 3mm }}
h2 b {{ width: 5mm; height: 5mm; display: inline-block }}
table {{ width: 100%; border-collapse: collapse; font-size: 7.2mm }}
th {{ text-align: right; font-size: 4.2mm; font-weight: 600; color: #666; padding: 0 0 1.5mm; text-transform: uppercase; letter-spacing: .3mm }}
th:first-child, td:first-child {{ text-align: left }}
td {{ padding: 2.3mm 0; border-bottom: .35mm solid #ddd; text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap }}
td:first-child {{ white-space: normal }}
.dr td:not(:first-child), .dr th:not(:first-child) {{ width: 19% }}
td:first-child {{ font-weight: 700 }}
.cols {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12mm }}
.note {{ font-size: 4.6mm; color: #444; margin-top: 2.5mm; line-height: 1.35 }}
.hl {{ background: #fff4cc; padding: 3.5mm 5mm; border-radius: 2mm; font-size: 5.4mm; margin-top: 4mm; line-height: 1.35 }}
footer {{ position: absolute; left: 18mm; right: 18mm; bottom: 13mm; display: flex; justify-content: space-between; align-items: flex-end; font-size: 5mm; line-height: 1.45 }}
footer svg {{ width: 30mm; height: 30mm }}
footer .q {{ display: flex; gap: 4mm; align-items: center; text-align: right; font-size: 4.4mm; color: #444 }}
</style><body>
<div class="bar top"><i style="background:#00AEEF"></i><i style="background:#EC008C"></i><i style="background:#FFF200"></i><i style="background:#111"></i></div>
<header><div><h1>Cennik<small>druk · ksero · zdjęcia — od ręki, na miejscu</small></h1></div><img src="data:image/svg+xml;base64,{logo}"></header>

<h2><b style="background:#00AEEF"></b>Druk i ksero</h2>
<table class=dr><tr><th>format</th><th>czarno-biały</th><th>cz-b dwustronnie</th><th>kolor</th><th>kolor dwustronnie</th></tr>{rows(druk)}</table>
<p class="note">Cena za kartkę (papier 80–90 g). Ksero w tej samej cenie co druk. Od 50 kartek −20%, od 200 kartek −35%.</p>

<div class="cols">
<div><h2><b style="background:#111"></b>Druk na kartonie</h2>
<table><tr><th>format</th><th>kolor, karton 200–300 g</th></tr>{rows(karton)}</table>
<p class="note">Zaproszenia, dyplomy, okładki, podziękowania.</p></div>
<div><h2><b style="background:#EC008C"></b>Zdjęcia do dokumentów</h2>
<table><tr><th>usługa</th><th>cena</th></tr><tr><td>Dowód, paszport, prawo jazdy, legitymacja, wiza</td><td>{zl(dok)}</td></tr></table>
<p class="note">Zdjęcie robimy na miejscu, zgodnie z wymaganiami urzędu. Wydruk od ręki.</p></div>
</div>

<div class="cols">
<div><h2><b style="background:#FFF200;outline:.3mm solid #ccc"></b>Odbitki zdjęć</h2>
<table><tr><th>format (cm)</th><th>za sztukę</th></tr>{rows(zdj)}</table>
<p class="note">Papier fotograficzny: błyszczący, satynowy lub matowy. Ze zdjęć z telefonu, pendrive'a lub maila.</p></div>
<div><h2><b style="background:#FFF200;outline:.3mm solid #ccc"></b>Powiększenia</h2>
<table><tr><th>format (cm)</th><th>za sztukę</th></tr>{rows(pow_)}</table>
<p class="note">Inne formaty do 70 × 100 cm i druk fine art na papierach Hahnemühle – zapytaj.</p></div>
</div>

<p class="hl"><b>Wyślij pliki przed przyjściem:</b> kontakt@aiprints.pl lub WhatsApp 609 040 274 – wydrukujemy, zanim dojdziesz. Ceny brutto (z VAT), grudzień 2026.</p>

<footer><div><b>AiPrints.pl – pracownia druku i personalizacji</b><br>ul. Okrężna 98B, 41-500 Chorzów · 609 040 274<br>Grawer, druk UV, kryształy ze zdjęciem, banery, druk 3D – <b>aiprints.pl</b></div>
<div class="q"><span>Pełny cennik<br>i zamówienia online</span>{qr}</div></footer>
<div class="bar bot"><i style="background:#00AEEF"></i><i style="background:#EC008C"></i><i style="background:#FFF200"></i><i style="background:#111"></i></div>
</body></html>"""

out = sys.argv[1] if len(sys.argv) > 1 else 'cennik.pdf'
pathlib.Path(out).with_suffix('.html').write_text(html, encoding='utf-8')
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page()
    pg.set_content(html); pg.wait_for_timeout(300)
    pg.pdf(path=out, width='297mm', height='420mm', print_background=True)
    pg.set_viewport_size({'width': 1123, 'height': 1587}); pg.screenshot(path=str(pathlib.Path(out).with_suffix('.png')))
    b.close()
print(out)
