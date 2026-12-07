#!/usr/bin/env python3
"""Kartka A6 z QR do opinii Google (na ladę / do paczki).
Uruchom: python3 kartka.py <katalog_wyjściowy>
Tworzy: kartka-opinie-A6.pdf (1 szt., 105×148 mm) i kartka-opinie-A4x4.pdf (4 szt. na A4 do cięcia, linie cięcia w rogach)
oraz podglad.png."""
import sys, base64, pathlib, segno
from playwright.sync_api import sync_playwright

R = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.')
OUT.mkdir(parents=True, exist_ok=True)
REVIEW = 'https://g.page/r/CSmfvq_Mlh6gEBM/review'
logo = base64.b64encode((R / 'public/img/logo.svg').read_bytes()).decode()
qr = segno.make(REVIEW, error='q').svg_inline(scale=8, dark='#111', border=2, omitsize=True)
star = '<svg viewBox="0 0 24 24"><path d="M12 2l2.9 6.9 7.1.6-5.4 4.7 1.7 7.3L12 17.8 5.7 21.5l1.7-7.3L2 9.5l7.1-.6z" fill="#FBBC04"/></svg>'

CARD = f"""<div class=card>
<div class=bar><i style="background:#00AEEF"></i><i style="background:#EC008C"></i><i style="background:#FFF200"></i><i style="background:#111"></i></div>
<img class=logo src="data:image/svg+xml;base64,{logo}">
<h1>Dziękujemy!</h1>
<p class=lead>Jeśli jesteś zadowolony, zostaw nam opinię w Google — to dla małej pracowni ogromna pomoc.</p>
<div class=stars>{star*5}</div>
<div class=qr>{qr}</div>
<p class=how>Zeskanuj aparatem telefonu<br><b>zajmie 30 sekund</b></p>
<p class=foot>AiPrints.pl · ul. Okrężna 98B, Chorzów · 609 040 274</p>
</div>"""

CSS = """
* { box-sizing: border-box; margin: 0 }
body { font-family: Inter, 'Helvetica Neue', Arial, sans-serif; color: #111 }
.card { width: 105mm; height: 148mm; position: relative; padding: 13mm 10mm 8mm; text-align: center; overflow: hidden; background: #fff }
.bar { position: absolute; top: 0; left: 0; right: 0; height: 3.5mm; display: flex } .bar i { flex: 1 }
.logo { height: 11mm; margin-bottom: 6mm }
h1 { font-size: 11mm; font-weight: 800; letter-spacing: -.3mm; line-height: 1 }
.lead { font-size: 4.1mm; line-height: 1.38; margin: 3.5mm 2mm 4mm; color: #333 }
.stars { display: flex; justify-content: center; gap: 1.2mm; margin-bottom: 4mm }
.stars svg { width: 7mm; height: 7mm }
.qr { width: 42mm; height: 42mm; margin: 0 auto; padding: 0 }
.qr svg { width: 100%; height: 100% }
.how { font-size: 3.8mm; line-height: 1.4; margin-top: 3.5mm; color: #333 }
.how b { color: #EC008C }
.foot { position: absolute; left: 0; right: 0; bottom: 6mm; font-size: 2.9mm; color: #777 }
"""

one = f"<!doctype html><html lang=pl><meta charset=utf-8><style>@page{{size:105mm 148mm;margin:0}}{CSS}</style><body>{CARD}"
crop = "<div class=crop></div>"
sheet = f"""<!doctype html><html lang=pl><meta charset=utf-8><style>@page{{size:210mm 297mm;margin:0}}{CSS}
.grid {{ display: grid; grid-template-columns: 105mm 105mm; grid-template-rows: 148mm 148mm; width: 210mm; height: 296mm; margin-top: .5mm }}
.card {{ outline: .1mm dashed #ccc }}
</style><body><div class=grid>{CARD*4}</div>"""

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    pg.set_content(one); pg.wait_for_timeout(300)
    pg.pdf(path=str(OUT / 'kartka-opinie-A6.pdf'), width='105mm', height='148mm', print_background=True)
    pg.set_viewport_size({'width': 397, 'height': 560})
    pg.screenshot(path=str(OUT / 'podglad.png'), full_page=True)
    pg.set_content(sheet); pg.wait_for_timeout(300)
    pg.pdf(path=str(OUT / 'kartka-opinie-A4x4.pdf'), width='210mm', height='297mm', print_background=True)
    b.close()
print('ok', OUT)
