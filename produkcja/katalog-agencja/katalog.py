#!/usr/bin/env python3
"""Katalog-oferta do zostawienia w lokalu: A5, 4 strony (A4 składane na pół).
Użycie: python3 katalog.py restauracje|salony OUTDIR [--draft]
  --draft  żółte karteczki „DO POTWIERDZENIA” przy cenach i propozycjach (podgląd dla Artura)
Zdjęcia: jeśli w OUTDIR/foto/<slot>.jpg leży plik, trafia w miejsce ramki „Miejsce na zdjęcie”.
Wynik: OUTDIR/<wariant>.html → render.mjs robi PDF A5 ze spadem 3 mm i arkusze A4 (dupleks, krótka krawędź)."""
import os, re, sys, html, segno

V = sys.argv[1]; OUT = sys.argv[2]; DRAFT = '--draft' in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
IMG = os.path.join(REPO, 'public', 'img')
FONTS = os.environ.get('FONTS', '/tmp/kat/fonts')

def esc(s): return html.escape(s, quote=True)

def qr_svg(url, dark='#111', light='transparent'):
    q = segno.make(url, error='m')
    import io
    b = io.BytesIO(); q.save(b, kind='svg', scale=1, border=0, dark=dark, light=None, xmldecl=False, svgns=True)
    s = b.getvalue().decode()
    w, h = q.symbol_size(scale=1, border=0)
    s = re.sub(r'<svg([^>]*?) width="\d+" height="\d+"', r'<svg\1', s, count=1)
    return s.replace('<svg ', f'<svg viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid meet" shape-rendering="crispEdges" style="width:100%;height:100%;display:block" ', 1)

def note(t):
    return f'<span class="note">{esc(t)}</span>' if DRAFT else ''

def slot(name, hint, cls=''):
    """Ramka na zdjęcie Artura albo zdjęcie z OUTDIR/foto/<name>.jpg."""
    for ext in ('jpg', 'jpeg', 'png', 'webp'):
        p = os.path.join(OUT, 'foto', f'{name}.{ext}')
        if os.path.exists(p):
            return f'<div class="ph has {cls}" style="background-image:url(\'file://{p}\')"></div>'
    return (f'<div class="ph {cls}"><div class="phin"><svg viewBox="0 0 24 24" class="cam"><path d="M4 7h3l2-2.5h6L17 7h3a1 1 0 0 1 1 1v10a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V8a1 1 0 0 1 1-1z" fill="none" stroke="currentColor" stroke-width="1.4"/><circle cx="12" cy="12.5" r="3.6" fill="none" stroke="currentColor" stroke-width="1.4"/></svg>'
            f'<b>Miejsce na zdjęcie</b><span>{esc(hint)}</span></div></div>')

def real(f, cap):
    return f'<div class="ph has real" style="background-image:url(\'file://{IMG}/realizacje/{f}\')"><i>{esc(cap)}</i></div>'

def phone(name, hint):
    return f'<div class="phone"><div class="scr">{slot(name, hint, "dark")}<div class="play">▶</div><div class="reel">ROLKA 9:16</div></div></div>'

# ---------- mini-projekty (przykładowe, wymyślony lokal) ----------
def menu_mock(title, rows, foot):
    r = ''.join(f'<div class="mr"><span>{esc(a)}</span><em></em><span>{esc(b)}</span></div>' for a, b in rows)
    return f'<div class="mock menu"><div class="mh">{esc(title)}</div>{r}<div class="mf">{esc(foot)}</div><div class="mqr">{qr_svg("https://aiprints.pl")}</div></div>'

def voucher_mock(kind, line, nr):
    return (f'<div class="mock vou"><div class="vk">VOUCHER PODARUNKOWY</div><div class="vt">{esc(kind)}</div>'
            f'<div class="vl">{esc(line)}</div><div class="vn">nr {esc(nr)} · ważny 6 miesięcy</div><div class="vs"></div></div>')

def sticker_mock(top, bottom):
    return (f'<div class="mock stk"><div class="st1">{esc(top)}</div><div class="sqr">{qr_svg("https://g.page/r/example/review")}</div>'
            f'<div class="st2">{esc(bottom)}</div><div class="stars">★★★★★</div></div>')

def poster_mock(name, k, t, p):
    return (f'<div class="mock pos">{slot(name, "danie dnia", "inpos")}<div class="pk">{esc(k)}</div>'
            f'<div class="pt">{esc(t)}</div><div class="pp">{esc(p)}</div></div>')

# ---------- treści ----------
C = {
'restauracje': dict(
  title='AiPrints.pl – oferta dla restauracji',
  kicker='Dla restauracji, kawiarni i bistro · Chorzów, Bytom i okolice',
  head='Ludzie najpierw<br><i>jedzą oczami.</i>',
  lead='Robię zdjęcia i rolki u Ciebie w lokalu, a potem drukuję z nich menu, plakaty i vouchery – we własnej pracowni w Chorzowie. Jedna osoba, od aparatu do gotowego wydruku.',
  cover=('okladka', 'Twoje danie z bliska, ciepłe światło – zdjęcie robi Artur'),
  ex_title='Co mogę dla Ciebie zrobić',
  ex_lead='Przykłady poniżej to projekty pokazowe. Na sesji robimy to samo z Twoimi daniami i Twoim wnętrzem.',
  examples=[
    ('Zdjęcia dań', 'Każde danie w tym samym świetle i stylu – do menu, wizytówki Google i aplikacji z dostawą.', slot('danie', 'danie z góry, na stole w lokalu')),
    ('Rolki na Instagram, Facebook, TikTok', 'Nowe danie, lunch dnia, kuchnia od kulis. Pionowo, z napisami, gotowe do publikacji.', phone('rolka', 'kadr z rolki z kuchni')),
    ('Menu', 'Na stół, na ścianę i do okna – z Twoimi zdjęciami i kodem QR do menu online.',
        menu_mock('Menu', [('Żurek na zakwasie', '19'), ('Rolada z kluskami', '42'), ('Pierogi ruskie', '28'), ('Sernik domowy', '16')], 'Bistro Przykładowe · projekt pokazowy')),
    ('Plakaty do okna i na ścianę', 'Lunch dnia, nowa karta, wydarzenie. Od A3 do banerów na ogródek – drukujemy na miejscu.',
        poster_mock('plakat', 'LUNCH DNIA', 'Zupa + drugie', '29 zł · 12–15')),
    ('Vouchery prezentowe', 'Kolacja na prezent – numerowane, na grubym papierze. W grudniu i przed Walentynkami to gotowy prezent.',
        voucher_mock('Kolacja dla dwojga', 'Bistro Przykładowe', '0127')),
    ('Naklejki z QR na stoliki', 'Kod do opinii w Google albo do menu online – przy kasie i na każdym stoliku.',
        sticker_mock('Smakowało?', 'Zostaw opinię')),
  ],
  steps=[('Sesja w lokalu', 'Przyjeżdżam przed otwarciem, z aparatem i światłem.'),
         ('Druk', 'Z tych zdjęć robimy menu, plakaty i vouchery.'),
         ('Na bieżąco', 'Jeśli chcesz – co miesiąc nowe treści i druk.')],
  packs=[
    dict(name='Sesja startowa', price='690 zł', unit='netto, jednorazowo', n='propozycja: 590–790 zł',
         items=['do 2 godzin w lokalu, przed otwarciem', 'zdjęcia do 15 dań + wnętrze i zespół',
                '2 rolki pionowe 15–30 s z napisami', 'zdjęcia gotowe do menu, Google i aplikacji z dostawą',
                'zdjęcia do dowolnego użytku Twojego lokalu']),
    dict(name='Druk z sesji', price='wycena', unit='od ręki, po sesji', n='',
         items=['menu, karty, podkładki na stół', 'plakaty od A3, banery na ogródek',
                'vouchery z numeracją, ulotki, naklejki z QR', 'projekt do akceptacji przed drukiem',
                'zwykle 2–3 dni robocze, odbiór lub dowóz']),
    dict(name='Lokal na bieżąco', price='990 zł', unit='netto / miesiąc', n='propozycja: 900–1200 zł; nazwa do wyboru', hl=True,
         items=['1 wizyta z aparatem w miesiącu', '3 posty i 1–2 rolki tygodniowo – publikuję po Twojej akceptacji',
                'nowe zdjęcia w wizytówce Google co miesiąc', '1 druk w miesiącu: plakat, ulotka albo menu dnia – z kodem QR',
                'krótkie podsumowanie: ile osób zeskanowało QR, ile obejrzało rolki', 'umowa miesięczna – bez długich zobowiązań']),
  ],
  promise=['Prawdziwe zdjęcia Twoich dań – nie zdjęcia z banku.',
           'Regularnie, co tydzień – bez proszenia się o posty.',
           'Druk na miejscu w Chorzowie, bez pośredników.',
           'Każdy wydruk ma własny kod QR – widzisz, ile osób z niego weszło.'],
  nopromise=['„Viralowych” zasięgów ani pełnej sali w tydzień.',
             'Cudów od „ekspertów od lejków sprzedażowych”.',
             'Kupowanych obserwujących ani fałszywych opinii.'],
  ai='AI pomaga mi w tle – przy opisach, wariantach grafik i obróbce. Jedzenie na zdjęciach jest zawsze Twoje i prawdziwe.',
  test=('Test bez ryzyka', 'Przyjdę i zrobię jedno zdjęcie Twojego dania za darmo. Porównasz z tym, co masz teraz – i zdecydujesz.'),
  qr='https://aiprints.pl/kontakt?utm_source=katalog&utm_medium=druk&utm_campaign=restauracje',
  need=['2 godziny przed otwarciem lokalu', 'dania z karty przygotowane do zdjęć', 'kilka słów o lokalu i o tym, co chcesz pokazać', 'dostęp do Instagrama i Facebooka – tylko w abonamencie'],
  meas='Każde menu, plakat, voucher i naklejka dostaje własny kod QR. Raz w miesiącu dostajesz jedną stronę z liczbami: ile osób zeskanowało kod z okna, ze stolika, z ulotki. Bez obietnic – po prostu widać, co działa.',
),
'salony': dict(
  title='AiPrints.pl – oferta dla salonów beauty',
  kicker='Dla salonów fryzjerskich, kosmetycznych i barberów · Chorzów i okolice',
  head='Twoja praca<br><i>zasługuje na lepsze zdjęcia.</i>',
  lead='Robię zdjęcia i rolki u Ciebie w salonie, a potem drukuję z nich cenniki, plakaty i karty podarunkowe – we własnej pracowni w Chorzowie. Jedna osoba, od aparatu do gotowego wydruku.',
  cover=('okladka', 'efekt zabiegu lub fryzury, światło dzienne – zdjęcie robi Artur'),
  ex_title='Co mogę dla Ciebie zrobić',
  ex_lead='Zdjęcia z podpisem „realizacja” to nasze prawdziwe prace w salonach. Reszta to projekty pokazowe.',
  examples=[
    ('Zdjęcia efektów i zespołu', 'Przed i po, detale, portrety zespołu – do Instagrama, Booksy i wizytówki Google.', slot('efekt', 'efekt zabiegu, przed / po')),
    ('Rolki na Instagram, Facebook, TikTok', 'Metamorfozy, zabieg krok po kroku, „dzień w salonie”. Pionowo, z napisami.', phone('rolka', 'kadr z metamorfozy')),
    ('Cennik usług', 'Na ladę, na ścianę i do okna – czytelny, z kodem QR do rezerwacji online.',
        menu_mock('Cennik', [('Strzyżenie damskie', 'od 90'), ('Koloryzacja', 'od 220'), ('Manicure hybrydowy', '110'), ('Henna i regulacja', '60')], 'Salon Przykładowy · projekt pokazowy')),
    ('Fototapety i ściany', 'Ściana, która robi zdjęcia za Ciebie – drukujemy i dopasowujemy na wymiar.', real('tapeta-salon-akwarela.jpg', 'realizacja AiPrints')),
    ('Karty podarunkowe', 'Zabieg na prezent – numerowane, eleganckie, sprzedają się przed świętami i na Dzień Matki.',
        voucher_mock('Zabieg na prezent', 'Salon Przykładowy', '0042')),
    ('Odzież dla zespołu', 'Koszulki i fartuchy z logo salonu i imieniem – spójny wygląd na zdjęciach i na co dzień.', real('koszulki-viktoria.jpg', 'realizacja AiPrints')),
  ],
  steps=[('Sesja w salonie', 'Przyjeżdżam z aparatem i światłem, w spokojnej godzinie.'),
         ('Druk', 'Z tych zdjęć robimy cennik, plakaty i karty podarunkowe.'),
         ('Na bieżąco', 'Jeśli chcesz – co miesiąc nowe treści i druk.')],
  packs=[
    dict(name='Sesja otwarcia', price='1490 zł', unit='netto, jednorazowo', n='propozycja',
         items=['do 3 godzin w salonie', 'zdjęcia efektów, wnętrza i portrety zespołu',
                '3 rolki pionowe 15–30 s z napisami', 'zdjęcia do Instagrama, Booksy i Google',
                'zdjęcia do dowolnego użytku Twojego salonu']),
    dict(name='Druk z sesji', price='wycena', unit='od ręki, po sesji', n='',
         items=['cenniki, plakaty, ulotki', 'karty podarunkowe z numeracją',
                'naklejki z QR do rezerwacji i opinii', 'fototapety i grafiki na witrynę',
                'projekt do akceptacji przed drukiem']),
    dict(name='Salon na Topie', price='890 zł', unit='netto / miesiąc', n='propozycja', hl=True,
         items=['wizyta z aparatem w salonie (do 2 h) co miesiąc', '12 postów i 4 rolki w miesiącu – publikuję po Twojej akceptacji',
                'nowe zdjęcia w wizytówce Google co miesiąc', '1 druk w miesiącu z kodem QR (plakat, ulotka, cennik)',
                'krótkie podsumowanie: ile osób zeskanowało QR, ile obejrzało rolki', 'umowa miesięczna – bez długich zobowiązań']),
  ],
  promise=['Prawdziwe zdjęcia Twoich klientek i Twojej pracy – nie zdjęcia z banku.',
           'Regularnie, co tydzień – bez proszenia się o posty.',
           'Druk na miejscu w Chorzowie, bez pośredników.',
           'Każdy wydruk ma własny kod QR – widzisz, ile osób z niego weszło.'],
  nopromise=['„Viralowych” zasięgów ani pełnego grafiku w tydzień.',
             'Cudów od „ekspertów od lejków sprzedażowych”.',
             'Kupowanych obserwujących ani fałszywych opinii.'],
  ai='AI pomaga mi w tle – przy opisach, wariantach grafik i obróbce. Efekty na zdjęciach są zawsze prawdziwe – bez filtrów, które zmieniają pracę.',
  test=('Test bez ryzyka', 'Przyjdę i zrobię jedno zdjęcie efektu Twojej pracy za darmo. Porównasz z tym, co masz teraz – i zdecydujesz.'),
  qr='https://aiprints.pl/kontakt?utm_source=katalog&utm_medium=druk&utm_campaign=salony',
  need=['2–3 godziny w spokojniejszym dniu', 'jedna lub dwie klientki, które zgodzą się na zdjęcia', 'kilka słów o salonie i o tym, co chcesz pokazać', 'dostęp do Instagrama i Facebooka – tylko w abonamencie'],
  meas='Każdy cennik, plakat, karta podarunkowa i naklejka dostaje własny kod QR. Raz w miesiącu dostajesz jedną stronę z liczbami: ile osób zeskanowało kod z witryny, z lady, z ulotki. Bez obietnic – po prostu widać, co działa.',
),
}[V]

logo_w = open(os.path.join(IMG, 'logo-white.svg')).read()
logo_k = open(os.path.join(IMG, 'logo.svg')).read()

def ul(xs): return '<ul>' + ''.join(f'<li>{esc(x)}</li>' for x in xs) + '</ul>'

ex = ''.join(f'<div class="ex"><div class="exv">{v}</div><h3>{esc(t)}</h3><p>{esc(d)}</p></div>' for t, d, v in C['examples'])
steps = ''.join(f'<div class="step"><b>{i+1}</b><h4>{esc(a)}</h4><p>{esc(b)}</p></div>' for i, (a, b) in enumerate(C['steps']))
packs = ''.join(
    f'<div class="pack{" hl" if p.get("hl") else ""}"><div class="pn">{esc(p["name"])}{note("nazwa?") if p.get("hl") else ""}</div>'
    f'<div class="pp"><b>{esc(p["price"])}</b><span>{esc(p["unit"])}</span>{note(p["n"]) if p["n"] else ""}</div>{ul(p["items"])}</div>'
    for p in C['packs'])

CMY = '<div class="cmy"><i style="background:#00AEEF"></i><i style="background:#EC008C"></i><i style="background:#FFE600"></i></div>'

doc = f'''<!doctype html><html lang="pl"><head><meta charset="utf-8"><title>{esc(C["title"])}</title><style>
@font-face{{font-family:IS;src:url(file://{FONTS}/InstrumentSerif-Regular.ttf)}}
@font-face{{font-family:IS;font-style:italic;src:url(file://{FONTS}/InstrumentSerif-Italic.ttf)}}
@font-face{{font-family:IT;font-weight:100 900;src:url(file://{FONTS}/InterTight.ttf)}}
@page{{size:154mm 216mm;margin:0}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
body{{font-family:IT,Inter,sans-serif;color:#141414;font-size:8.6pt;line-height:1.38}}
.pg{{width:154mm;height:216mm;position:relative;overflow:hidden;page-break-after:always;background:#F7F4EE}}
.in{{position:absolute;left:13mm;right:13mm;top:13mm;bottom:13mm}}
.dark{{background:#111;color:#F7F4EE}}
.k{{font-size:6.6pt;letter-spacing:.16em;text-transform:uppercase;font-weight:600}}
h1{{font-family:IS;font-weight:400;font-size:40pt;line-height:.98;letter-spacing:-.01em}}
h1 i,h2 i{{font-style:italic}}
h2{{font-family:IS;font-weight:400;font-size:24pt;line-height:1}}
h3{{font-size:8.4pt;font-weight:700;margin:2mm 0 .6mm}}
h4{{font-size:8.6pt;font-weight:700}}
p{{margin:0}}
.cmy{{display:flex;height:2.2mm}}.cmy i{{flex:1}}
.note{{display:inline-block;background:#FFE600;color:#111;font:700 6pt IT;letter-spacing:.02em;padding:.5mm 1.3mm;border-radius:.6mm;margin-left:1.5mm;vertical-align:middle;transform:rotate(-1.5deg);box-shadow:0 .4mm 1mm rgba(0,0,0,.25);white-space:nowrap;text-transform:none}}
.note:before{{content:"DO POTWIERDZENIA: "}}
/* ramki zdjęć */
.ph{{position:relative;width:100%;height:100%;border:.35mm dashed #9a948a;border-radius:2mm;background:#ECE7DE;display:flex;align-items:center;justify-content:center;text-align:center;color:#6d675e;overflow:hidden}}
.ph.dark{{background:#2a2826;border-color:#6b665f;color:#bdb6aa}}
.ph.has{{border:0;background-size:cover;background-position:center}}
.ph.real i{{position:absolute;left:1.5mm;bottom:1.5mm;background:#111;color:#fff;font:600 5.6pt IT;letter-spacing:.08em;text-transform:uppercase;padding:.6mm 1.4mm;border-radius:.6mm;font-style:normal}}
.phin{{padding:2mm}}.phin b{{display:block;font-size:6.8pt;letter-spacing:.06em;text-transform:uppercase}}.phin span{{display:block;font-size:6.2pt;margin-top:.6mm;line-height:1.25}}
.cam{{width:7mm;height:7mm;display:block;margin:0 auto 1mm}}
/* okładka */
.cover{{display:flex;flex-direction:column;padding:13mm 13mm 0}}.cover .top{{position:static}}
.cover .logo svg{{width:34mm;height:auto;display:block}}
.cover .kk{{margin-top:7mm;color:#bdb6aa}}
.cover h1{{margin-top:3mm;font-size:41pt}}
.cover .lead{{margin-top:4mm;font-size:9.4pt;line-height:1.4;color:#e6e0d6;max-width:112mm}}
.cover .big{{position:static;flex:1;margin:7mm 0 27mm}}
.cover .foot{{position:absolute;left:13mm;right:13mm;bottom:11mm;display:flex;justify-content:space-between;align-items:flex-end;font-size:8.4pt;color:#e6e0d6}}
.cover .foot b{{color:#fff;font-size:10pt;display:block}}
.cover .bar{{position:absolute;left:0;right:0;bottom:0}}
.cover .bar .cmy{{height:5.5mm}}
/* przykłady */
.exg{{display:grid;grid-template-columns:1fr 1fr;gap:4.2mm 5mm;margin-top:4.5mm}}
.exv{{height:37mm;position:relative}}
.ex p{{font-size:7.3pt;line-height:1.32;color:#3b3833}}
.lead2{{font-size:7.8pt;color:#5a554d;margin-top:1.5mm}}
/* telefon */
.phone{{height:100%;display:flex;justify-content:center}}
.phone .scr{{position:relative;height:100%;aspect-ratio:9/17;border:1.3mm solid #111;border-radius:3.2mm;overflow:hidden;background:#111}}
.phone .ph{{border-radius:0;border:0}}
.phone .phin span{{display:none}}.phone .phin b{{font-size:5.6pt}}.phone .cam{{width:5mm;height:5mm}}
.play{{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:7mm;height:7mm;border-radius:50%;background:rgba(255,255,255,.88);color:#111;font-size:7pt;display:flex;align-items:center;justify-content:center;padding-left:.6mm;opacity:.0}}
.reel{{position:absolute;left:0;right:0;bottom:1.3mm;text-align:center;color:#fff;font:700 4.6pt IT;letter-spacing:.1em}}
/* mini-projekty */
.mock{{height:100%;border-radius:1.6mm;overflow:hidden;position:relative;box-shadow:0 .6mm 2mm rgba(0,0,0,.16)}}
.menu{{background:#fffdf8;padding:3mm 4mm;border:.3mm solid #e3ddd1;width:62%;margin:0 auto}}
.menu .mh{{font-family:IS;font-size:15pt;text-align:center;line-height:1;margin-bottom:2mm}}
.mr{{display:flex;font-size:6pt;line-height:1.9;align-items:baseline}}.mr em{{flex:1;border-bottom:.25mm dotted #999;margin:0 1mm}}
.mf{{position:absolute;left:3mm;bottom:2.2mm;font-size:4.6pt;color:#8a847a;max-width:24mm;line-height:1.2}}
.mqr{{position:absolute;right:3mm;bottom:2.2mm;width:7mm;height:7mm}}
.vou{{background:#111;color:#F7F4EE;padding:4mm 5mm;margin:2mm 0;height:calc(100% - 4mm)}}
.vou .vk{{font:600 5.2pt IT;letter-spacing:.18em;color:#bdb6aa}}
.vou .vt{{font-family:IS;font-size:17pt;line-height:1;margin-top:2.5mm}}
.vou .vl{{font-size:6.6pt;margin-top:1.6mm;color:#e6e0d6}}
.vou .vn{{position:absolute;left:5mm;bottom:3mm;font-size:5.4pt;color:#bdb6aa}}
.vou .vs{{position:absolute;right:0;top:0;bottom:0;width:3mm;background:linear-gradient(#00AEEF 0 33%,#EC008C 33% 66%,#FFE600 66%)}}
.stk{{width:37mm;height:37mm;border-radius:50%;margin:0 auto;background:#fff;border:.3mm solid #e3ddd1;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}}
.stk .st1{{font-family:IS;font-size:12pt;line-height:1}}
.stk .sqr{{width:13mm;height:13mm;margin:1.4mm 0}}
.stk .st2{{font:700 5.6pt IT;letter-spacing:.08em;text-transform:uppercase}}
.stk .stars{{color:#EC008C;font-size:6pt;letter-spacing:.3mm}}
.pos{{width:62%;margin:0 auto;background:#111;color:#fff}}
.pos .inpos{{position:absolute;left:0;right:0;top:0;height:58%;border-radius:0;border:0;border-bottom:.3mm dashed #6b665f}}
.pos .inpos .phin span{{display:none}}.pos .inpos .phin b{{font-size:5.4pt}}.pos .inpos .cam{{width:5mm;height:5mm}}
.pos .pk{{position:absolute;left:3mm;top:62%;font:700 5.2pt IT;letter-spacing:.16em;color:#FFE600}}
.pos .pt{{position:absolute;left:3mm;top:70%;font-family:IS;font-size:12pt;line-height:1}}
.pos .pp{{position:absolute;left:3mm;bottom:2.5mm;font:600 6pt IT}}
/* pakiety */
.steps{{display:grid;grid-template-columns:repeat(3,1fr);gap:4mm;margin-top:4mm}}
.step b{{display:flex;width:6mm;height:6mm;border-radius:50%;background:#111;color:#fff;font-size:7.4pt;align-items:center;justify-content:center;margin-bottom:1.4mm}}
.step p{{font-size:7.2pt;color:#3b3833;line-height:1.3}}
.packs{{margin-top:5.5mm;display:grid;gap:3.2mm}}
.pack{{border:.3mm solid #d8d1c4;border-radius:2mm;padding:3mm 4mm;background:#fff;display:grid;grid-template-columns:40mm 1fr;column-gap:4mm}}
.pack.hl{{background:#111;color:#F7F4EE;border-color:#111}}
.pn{{font-family:IS;font-size:15pt;line-height:1.02;grid-column:1}}
.pp{{grid-column:1;margin-top:1.4mm}}.pp b{{font-size:15pt;font-weight:800;display:block;line-height:1.1}}.pp span{{font-size:6.8pt;color:#7a746a}}
.pack.hl .pp span{{color:#bdb6aa}}
.pack ul{{grid-column:2;grid-row:1/span 2;list-style:none;font-size:7.3pt;line-height:1.33}}
.pack li{{padding-left:3.2mm;position:relative;margin-bottom:.7mm}}.pack li:before{{content:"";position:absolute;left:0;top:1.35mm;width:1.5mm;height:1.5mm;border-radius:50%;background:#EC008C}}
.pack.hl li:before{{background:#FFE600}}
.pack .note{{display:block;width:auto;max-width:40mm;white-space:normal;margin:1.2mm 0 0;line-height:1.25}}
.tag{{position:absolute;right:13mm;top:13mm}}
/* tył */
.need{{margin-top:4mm;background:#ECE7DE;border-radius:2mm;padding:3mm 4mm}}.need ul{{list-style:none;font-size:7.3pt;margin-top:1mm;columns:2;column-gap:5mm}}.need li{{padding-left:3mm;position:relative;margin-bottom:.6mm;break-inside:avoid}}.need li:before{{content:"–";position:absolute;left:0}}
.meas{{margin-top:4.5mm;display:grid;grid-template-columns:17mm 1fr;gap:4mm;align-items:center;border:.3mm solid #d8d1c4;border-radius:2mm;padding:3mm 4mm;background:#fff}}.meas p{{font-size:7.6pt;line-height:1.35;margin-top:.8mm;color:#3b3833}}.mq{{width:17mm;height:17mm}}
.cols{{display:grid;grid-template-columns:1fr 1fr;gap:6mm;margin-top:4mm}}
.yes li,.no li{{list-style:none;padding-left:4.4mm;position:relative;margin-bottom:1.4mm;font-size:7.8pt;line-height:1.32}}
.yes li:before{{content:"✓";position:absolute;left:0;font-weight:800;color:#00a2de}}
.no li:before{{content:"✕";position:absolute;left:0;font-weight:800;color:#EC008C}}
.ai{{margin-top:3mm;font-size:7.6pt;color:#3b3833;border-left:1mm solid #FFE600;padding-left:3mm}}
.test{{margin-top:5mm;background:#FFE600;border-radius:2mm;padding:4mm 5mm}}
.test h2{{font-size:19pt}}.test p{{font-size:8.6pt;margin-top:1.2mm}}
.contact{{position:absolute;left:0;right:0;bottom:0;height:62mm;background:#111;color:#F7F4EE;padding:8mm 13mm 0}}
.contact .who{{display:grid;grid-template-columns:30mm 1fr 30mm;gap:5mm;align-items:center}}
.contact .face{{height:36mm}}
.contact h2{{font-size:16.5pt}}
.contact .ln{{font-size:8.6pt;line-height:1.55;margin-top:1.6mm;color:#e6e0d6}}
.contact .ln b{{color:#fff;font-size:11pt}}
.contact .q{{background:#fff;padding:2mm;border-radius:1.4mm}}.contact .q div{{aspect-ratio:1}}
.contact .ql{{font-size:5.8pt;text-align:center;color:#bdb6aa;margin-top:1.2mm;letter-spacing:.04em}}
.contact .lg svg{{width:26mm;height:auto}}
.contact .bar{{position:absolute;left:0;right:0;bottom:0}}.contact .cmy{{height:5.5mm}}
.pnum{{position:absolute;bottom:8mm;font-size:6pt;color:#9a948a;letter-spacing:.1em}}
</style></head><body>

<section class="pg dark cover">
  <div class="top"><div class="logo">{logo_w}</div>
  <div class="k kk">{esc(C["kicker"])}</div>
  <h1>{C["head"]}</h1>
  <p class="lead">{esc(C["lead"])}</p></div>
  <div class="big">{slot(*C["cover"], "dark")}</div>
  <div class="foot"><div><b>Artur Dombrowski</b>AiPrints.pl · ul. Okrężna 98B, Chorzów</div><div style="text-align:right"><b>609 040 274</b>firmy@aiprints.pl</div></div>
  <div class="bar">{CMY}</div>
</section>

<section class="pg"><div class="in">
  <div class="k" style="color:#EC008C">Przykłady</div>
  <h2>{esc(C["ex_title"])}</h2>
  <p class="lead2">{esc(C["ex_lead"])}</p>
  <div class="exg">{ex}</div>
</div><div class="pnum" style="left:13mm">2</div></section>

<section class="pg"><div class="in">
  <div class="k" style="color:#00a2de">Jak to działa</div>
  <h2>Zaczynamy od jednej sesji.<br><i>Reszta, jeśli zechcesz.</i></h2>
  <div class="steps">{steps}</div>
  <div class="packs">{packs}</div>
  <div class="need"><h4>Czego potrzebuję od Ciebie</h4>{ul(C["need"])}</div>
  <p style="font-size:6.6pt;color:#7a746a;margin-top:3mm">Ceny netto, doliczamy 23% VAT. Dojazd na terenie Chorzowa, Bytomia, Świętochłowic, Siemianowic i Katowic w cenie.{note("dojazd / obszar")}</p>
</div><div class="pnum" style="right:13mm">3</div></section>

<section class="pg"><div class="in">
  <div class="k" style="color:#EC008C">Uczciwie</div>
  <h2>Co obiecuję – <i>a czego nie.</i></h2>
  <div class="cols"><ul class="yes">{''.join(f"<li>{esc(x)}</li>" for x in C["promise"])}</ul><ul class="no">{''.join(f"<li>{esc(x)}</li>" for x in C["nopromise"])}</ul></div>
  <p class="ai">{esc(C["ai"])}</p>
  <div class="meas"><div class="mq">{qr_svg("https://aiprints.pl/?utm_source=przyklad")}</div><div><h4>Jak sprawdzisz, czy to działa</h4><p>{esc(C["meas"])}</p></div></div>
  <div class="test"><h2>{esc(C["test"][0])}{note("oferta gratis")}</h2><p>{esc(C["test"][1])}</p></div>
</div>
<div class="contact"><div class="who">
  <div class="face">{slot("artur", "Artur w pracowni, przy drukarce lub z aparatem", "dark")}</div>
  <div><h2>Umówmy się na 15 minut.</h2><p class="ln">Pokażę przykłady na żywo i powiem uczciwie, co ma sens w Twoim lokalu.<br><b>609 040 274</b><br>firmy@aiprints.pl · aiprints.pl<br>Pracownia: ul. Okrężna 98B, Chorzów</p></div>
  <div><div class="q"><div>{qr_svg(C["qr"])}</div></div><div class="ql">zeskanuj – napisz do mnie</div></div>
</div><div class="bar">{CMY}</div></div>
</section>
</body></html>'''

os.makedirs(OUT, exist_ok=True)
fn = os.path.join(OUT, f'{V}{"-draft" if DRAFT else ""}.html')
open(fn, 'w').write(doc)
print(fn)
