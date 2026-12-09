# Katalog produktów A4 – broszura zszywana (A3 składane) do druku na Xerox C75.
#   python3 tools/katalog_a4.py [katalog_wyjściowy]      (domyślnie /mnt/project-files/katalog/)
# Dane: src/data/catalog.json (produkty, ceny ze sklepu – ceny regularne brutto), realizacje.json, zdjęcia z public/img.
# Wynik:
#   katalog-a4-strony-ze-spadem.pdf   – strony A4 (210×297) ze spadem 3 mm od zewnątrz (213×303; grzbiet bez spadu),
#   katalog-a4-strony-bez-spadu.pdf   – strony A4 do sterownika Xerox („Tworzenie broszury” na A3),
#   katalog-a4-broszura-SRA3.pdf      – impozycja: arkusze SRA3 (450×320) po 2 strony, kolejność do zszycia, znaczniki cięcia,
#   podglad-*.jpg                     – podgląd stron.
# Wymaga: playwright (node), pypdf, reportlab, segno, Pillow, pdftoppm; fonty z node_modules (@fontsource).
import json, os, re, sys, html, hashlib, subprocess, datetime, io, tempfile
from PIL import Image, ImageOps

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTD = sys.argv[1] if len(sys.argv) > 1 else '/mnt/project-files/katalog'
os.makedirs(OUTD, exist_ok=True)
W = tempfile.mkdtemp(prefix='kat-a4-'); os.makedirs(W + '/t')
cat = json.load(open(B + '/src/data/catalog.json'))
DUZY = os.environ.get('WERSJA') == 'duzy'   # WERSJA=duzy TOM=1|2 → katalog rozszerzony w 2 tomach: 4 produkty na stronę, duże zdjęcia, pełne opisy techniczne
TOM = os.environ.get('TOM', '1') if DUZY else ''
TOMY = {'1': ('Tom 1 – prezenty, zdjęcia, fine art, grawer, druk 3D', ['gotowe-prezenty', 'prezenty-ze-zdjeciem', 'odbitki-zdjec', 'dla-fotografow', 'sesje-i-zdjecia', 'prezenty-z-grawerem', 'slub-i-okazje', 'koszulki-kubki-gadzety', 'wydruki-3d']),
        '2': ('Tom 2 – firmy, salony, wielki format, wspólnoty, szkoły, pamięć', ['druk-wielkoformatowy', 'dla-firm', 'salony-beauty', 'wspolnoty-i-spoldzielnie', 'szkoly-i-przedszkola', 'cmentarz-i-pogrzeb'])}
PFX = f'katalog-a4-duzy-tom{TOM}' if DUZY else 'katalog-a4'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from katalog_spec import spec
REAL = json.load(open(B + '/src/data/realizacje.json'))
E = lambda s: html.escape(str(s or ''))
TODAY = datetime.date.today()
MIES = ['stycznia', 'lutego', 'marca', 'kwietnia', 'maja', 'czerwca', 'lipca', 'sierpnia', 'września', 'października', 'listopada', 'grudnia']
DATA = f'{TODAY.day} {MIES[TODAY.month - 1]} {TODAY.year}'

def thumb(src, w=760, ratio=None):
    """JPG do PDF (~300 dpi przy szerokości karty). ratio = przycięcie (szer/wys)."""
    f = B + '/public/' + src.lstrip('/')
    if not os.path.exists(f): return ''
    h = hashlib.md5(f'{src}{w}{ratio}'.encode()).hexdigest()[:12]; o = f'{W}/t/{h}.jpg'
    if not os.path.exists(o):
        im = ImageOps.exif_transpose(Image.open(f)).convert('RGB')
        if ratio: im = ImageOps.fit(im, (w, round(w / ratio)), Image.LANCZOS, centering=(.5, .45))
        else: im.thumbnail((w, w * 2), Image.LANCZOS)
        im.save(o, quality=86, optimize=True)
    return 't/' + os.path.basename(o)

zl = lambda v: (('%d' % v) if v == int(v) else ('%.2f' % v).replace('.', ',')) + ' zł'
ALL = [p for p in cat['products'] if p['cat'] != 'na-swieta' and p.get('img')]
prods = [p for p in ALL if p['cat'] in TOMY[TOM][1]] if DUZY else ALL
BYS = {p['slug']: p for p in cat['products']}

def price_of(p):
    if not p.get('price') or p.get('quote'): return 'wycena indywidualna'
    t = re.sub(r'\s*\(.*\)$', '', p['priceText'] or '')
    if len(t) > 30: t = ('od ' + zl(p['tiers'][0]['p'])) if p.get('tiers') else zl(p['price'])
    return t
def tiers_of(p):  # rabaty ilościowe z nawiasu priceText („5+ 42, 10+ 37”)
    m = re.search(r'\((.*)\)$', p.get('priceText') or '')
    if not (m and re.match(r'\d+\+', m.group(1))): return ''
    return ' · '.join(re.sub(r'^(\d+)\+\s*(.*)$', r'\1+ szt. \2 zł', x.strip()) for x in m.group(1).split(','))
def short(t, n=96):
    t = re.sub(r'\s+', ' ', t or '').strip()
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0].rstrip(',;:') + '…'
def mach_prods(rx, n=5, cats=None):
    ps = [p for p in ALL if re.search(rx, p.get('machine') or '') and (not cats or p['cat'] in cats)]
    return sorted(ps, key=lambda p: -(p.get('score') or 0))[:n]

# ————————————————— strony —————————————————
pages = []  # (html, klasa)
def page(body, cls=''): pages.append((body, cls))

# 1. okładka
covimgs = ['img/f/krysztal-para-sq.jpg', 'img/hf/niesmiertelnik-1.jpg', 'img/realizacje/lunchtime-numery-komplet.jpg', 'img/hf/karafka-grawer-sq.jpg',
           'img/realizacje/fototapeta-salon.jpg', 'img/hf/kalendarz-adwentowy-mikolaj-1.jpg', 'img/site/pracownia/fine-art.jpg', 'img/hf/deska-do-krojenia-1.jpg', 'img/realizacje/przedszkole-drzwi.jpg']
covimgs = [c for c in covimgs if os.path.exists(B + '/public/' + c)][:9]
page(f'''<div class="cov">
 <div class="cov-grid">{''.join(f'<img src="{thumb(c, 700, 1)}">' for c in covimgs)}</div>
 <div class="cov-txt">
  <img src="{B}/public/img/logo-white.svg" class="cov-logo">
  <p class="eyebrow light">Katalog produktów · {TODAY.year}/{TODAY.year + 1}</p>
  <h1 class="cov-h">Twoje zdjęcie, imię, logo –<br><em>zrobione w naszej pracowni.</em></h1>
  <p class="cov-lead">Prezenty z grawerem i zdjęciem, kryształy 3D, druk UV, odbitki i fine art, koszulki i kubki, druk wielkoformatowy, oznakowanie dla firm, szkół i wspólnot, druk 3D. W środku {len(prods)} produktów z cenami, opisem materiałów i wykonania oraz opis wszystkich technik i maszyn.</p>{f'<p class="cov-tom">{E(TOMY[TOM][0])}</p>' if DUZY else ''}
  <div class="cov-foot"><b>AiPrints.pl</b> · ul. Okrężna 98B, 41-500 Chorzów · tel. 609 040 274 · kontakt@aiprints.pl · <b>aiprints.pl</b></div>
 </div></div>''', 'dark nonum')

# 2. o pracowni + spis treści (uzupełniany po złożeniu)
page(f'''<p class="eyebrow">O pracowni</p>
<h2 class="h2">Wszystko powstaje <em>u nas</em>.</h2>
<div class="two">
 <div><p class="lead">Projekt, grawer, druk, kontrola i pakowanie odbywają się w jednej pracowni przy ul. Okrężnej 98B w Chorzowie. Dlatego pokazujemy projekt przed produkcją, pilnujemy terminów i odpowiadamy za każdy egzemplarz.</p>
 <ul class="ticks">
  <li><b>Projekt do akceptacji</b> – przy produktach personalizowanych produkcję zaczynamy po Twoim „tak”.</li>
  <li><b>Od 1 sztuki do serii</b> – prezent dla jednej osoby albo kilkaset upominków z logo.</li>
  <li><b>Faktura VAT</b> dla firm, szkół, wspólnot i instytucji.</li>
  <li><b>Wycena w 24 h</b> w dni robocze – wystarczy opis, zdjęcie albo plik.</li>
  <li><b>Paczkomat 5 zł</b>, kurier 19,99 zł, odbiór w Chorzowie 0 zł, <b>od 149 zł dostawa gratis</b>.</li>
 </ul></div>
 <img src="{thumb('img/site/pracownia.jpg', 900, 0.8)}" class="ph">
</div>
<h3 class="h3">Spis treści</h3>
<div class="toc">@@TOC@@</div>''')

# 3. techniki i maszyny
TECH = [
 dict(t='Grawer i cięcie laserowe', m='Laser xTool X1 · moduły CO₂ i dioda 20 W · przystawka RA3', img='img/site/pracownia/laser.jpg',
      how='Wiązka lasera odparowuje cienką warstwę materiału (grawer) albo przecina go na wylot (cięcie). Moduł CO₂ tnie akryl i grubsze drewno, dioda 20 W szybko graweruje drewno, skórę i powłoki. Linie są ostre, a napis nie zetrze się z czasem, bo jest wypalony w materiale.',
      mat='drewno, sklejka, MDF, bambus, akryl (plexi), skóra, korek, karton, filc, szkło (matowienie), łupek',
      use=['deski do krojenia, pudełka, skrzynki na wino', 'tabliczki, szyldy, litery i logo z plexi', 'dekoracje warstwowe, ozdoby, zawieszki', 'grawer dookoła na butelkach i szklankach (RA3)', 'gumki do pieczątek'],
      plus='Trwały, czysty grawer bez farby; precyzyjne cięcie kształtów z pliku. Ze względów bezpieczeństwa nie tniemy PVC ani pianki PU.', rx=r'xTool X1 \(CO|RA3'),
 dict(t='Znakowanie metalu laserem MOPA', m='Laser xTool MOPA 60 W', img='img/hf/wizytowki-metalowe-1.jpg',
      how='Laser światłowodowy z regulowanym impulsem zmienia powierzchnię metalu: graweruje głęboko, czernieje lub – na stali – barwi ją na kolory. Znak jest częścią metalu, nie nadrukiem.',
      mat='stal nierdzewna, aluminium anodowane, mosiądz, metale powlekane, niektóre tworzywa',
      use=['nieśmiertelniki i zdjęcia na blasze', 'biżuteria: naszyjniki, bransoletki', 'termosy, długopisy, wizytówki metalowe', 'monety pamiątkowe, tabliczki znamionowe'],
      plus='Odporne na ścieranie, wodę i zmywarkę; drobne napisy i zdjęcia w wysokiej rozdzielczości.', rx=r'MOPA'),
 dict(t='Grawer 3D w krysztale i szkle', m='Laser xTool X1 · moduł UV 5 W', img='img/f/krysztal-para-sq.jpg',
      how='Laser ultrafioletowy tworzy wewnątrz kryształu K9 tysiące mikroskopijnych punktów. Ze zdjęcia powstaje przestrzenny obraz zawieszony w środku bryły – powierzchnia zostaje gładka.',
      mat='kryształ K9 (prostokąty, serce, kość), szkło, akryl, tworzywa wrażliwe na UV',
      use=['kryształy ze zdjęciem pary, rodziny, pupila', 'statuetki i medale kryształowe', 'zawieszki kryształowe na choinkę', 'precyzyjne znakowanie szkła'],
      plus='Grawer jest w środku, więc nie zetrze się nigdy. Na podstawce LED kryształ pięknie świeci.', rx=r'UV 5 W'),
 dict(t='Druk UV bezpośrednio na przedmiocie', m='Drukarka UV GoArt A3 · głowice i3200 · CMYK + biały + lakier', img='img/site/pracownia/uv.jpg',
      how='Farba jest utwardzana światłem UV w chwili nadruku, więc od razu jest sucha i odporna. Biały podkład pozwala drukować na ciemnym i przezroczystym, a lakier daje wypukły efekt 3D.',
      mat='akryl, szkło, lustro, drewno, sklejka, łupek, metal, tworzywa, etui; przedmioty obłe w przystawce obrotowej',
      use=['zdjęcia na akrylu, „polaroidy”, tabliczki z plexi', 'numery stolików, menu, cenniki, stojaki', 'etui, powerbanki i gadżety z logo', 'butelki, kubki, świece – druk dookoła'],
      plus='Pełny kolor i biel na prawie każdym twardym materiale, od 1 sztuki, bez kosztów matryc.', rx=r'GoArt UV A3(?! \(UV DTF)'),
 dict(t='Naklejki UV DTF bez tła', m='Drukarka UV GoArt A3 · folia transferowa A/B', img='img/hf/naklejki-uv-dtf-1.jpg',
      how='Grafikę drukujemy farbą UV z bielą i lakierem na folii z klejem, potem zabezpieczamy folią transportową. Po przyklejeniu zostaje sam nadruk – bez tła i bez krawędzi naklejki.',
      mat='szkło, metal, plastik, drewno lakierowane, kask, motocykl, butelka, kubek – każda twarda, gładka powierzchnia',
      use=['logo na szkło i opakowania', 'oznaczenia na sprzęt i motocykle', 'naklejki na kubki, butelki, laptopy'],
      plus='Wygląda jak nadruk fabryczny, wytrzymuje mycie; arkusz 30×40 cm mieści wiele wzorów.', rx=r'UV DTF'),
 dict(t='Druk lateksowy wielkoformatowy', m='HP Latex 375 · RIP Caldera · szerokość do 1,6 m', img='img/site/pracownia/plotter.jpg',
      how='Farby lateksowe na bazie wody utrwalane ciepłem, pliki przygotowuje RIP Caldera: wydruk wychodzi suchy, bez zapachu, odporny na słońce i deszcz. Nadaje się do wnętrz – także sal dziecięcych.',
      mat='banery, siatki mesh, folie samoprzylepne, folia OWV, fototapety (flizelina), płótno, papier plakatowy',
      use=['banery i siatki na ogrodzenie', 'fototapety i tapety na wymiar', 'oklejanie witryn i drzwi', 'plakaty A2–B0, roll-upy, potykacze'],
      plus='Duże formaty w żywych kolorach, bez rozpuszczalników; montaż oznakowania na Śląsku.', rx=r'Latex'),
 dict(t='Cięcie ploterem i naklejki po obrysie', m='Ploter tnący Summa S3 · OPOS', img='img/site/pracownia/naklejki.jpg',
      how='Nóż plotera wycina folię dokładnie po linii z pliku – także po obrysie wydrukowanej grafiki, dzięki znacznikom odczytywanym przez czujnik optyczny OPOS.',
      mat='folie samoprzylepne kolorowe i wylewane, folia mrożona, flex do odzieży, wydruki z HP Latex',
      use=['litery i logo z folii na witryny i auta', 'naklejki po obrysie, etykiety', 'grafiki ścienne, szablony', 'folia flex na koszulki'],
      plus='Napisy z jednolitej folii bez tła, precyzyjne kształty, odporność na warunki zewnętrzne.', rx=r'Summa'),
 dict(t='Druk fine art (giclée) i Digigraphie®', m='Epson SureColor P9500 · RIP Mirage · do 44" · EIZO ColorEdge CG319X', img='img/site/pracownia/fine-art.jpg',
      how='Druk pigmentowy giclée na papierach muzealnych. Kolor przygotowujemy na monitorze EIZO z kalibracją sprzętową, a drukujemy przez RIP Mirage z profilami każdego papieru, a dla artystów wydajemy certyfikowane edycje Digigraphie® by Epson.',
      mat='papiery bawełniane i barytowe Hahnemühle i ImPrime (Photo Rag, Baryta, German Etching i in.), płótno',
      use=['wydruki fotografii na wystawy i do ramy', 'reprodukcje obrazów, limitowane edycje', 'portfolio, wydruki próbne', 'plakaty i mapy dekoracyjne'],
      plus='Trwałość pigmentów liczona w dziesięcioleciach, głęboka czerń, wierny kolor.', rx=r'P9500'),
 dict(t='Odbitki fotograficzne DryLab', m='Epson SureLab D1000', img='img/site/pracownia/odbitki.jpg',
      how='Minilab fotograficzny drukuje atramentem na papierze fotograficznym – błyszczącym, satynowym lub matowym – szybko i w powtarzalnym kolorze.',
      mat='papier fotograficzny Epson: błysk, satyna, mat; formaty 10×15–20×30 cm',
      use=['odbitki z telefonu i aparatu', 'zdjęcia do dokumentów od ręki', 'polaroidy, magnesy, kalendarze', 'przypinki i dyplomy ze zdjęciem'],
      plus='Od jednej odbitki po setki zdjęć z wesela; papier bez dopłaty za rodzaj.', rx=r'D1000'),
 dict(t='Sublimacja', m='Epson SureColor F500 · prasy termiczne (do 60×40 cm)', img='img/hf/kubek-magiczny-1.jpg',
      how='Wydruk na papierze transferowym przenosimy prasą w wysokiej temperaturze – barwnik przechodzi w gaz i wnika w powłokę lub włókno poliestrowe. Nadruk staje się częścią materiału.',
      mat='kubki z powłoką, poliester (białe koszulki, poduszki, kominy), aluminium i łupek do sublimacji, puzzle, podkładki',
      use=['kubki, także magiczne', 'poduszki, torby, worki na kapcie', 'fotopanele i zdjęcia na łupku', 'gadżety z logo szkoły i firmy'],
      plus='Nadruk nie pęka, nie odkleja się i nie schodzi w praniu.', rx=r'F500'),
 dict(t='Nadruk folią flex', m='Ploter Summa S3 + prasa termotransferowa', img='img/realizacje/koszulki-viktoria.jpg',
      how='Napis lub logo wycinamy ploterem z folii flex, wybieramy nadmiar i wprasowujemy w tkaninę. Sprawdza się na bawełnie i ciemnych koszulkach.',
      mat='bawełna i mieszanki: koszulki, bluzy, fartuchy, torby; także odzież powierzona przez klienta',
      use=['koszulki firmowe z logo', 'koszulki dla zespołów z imieniem i numerem', 'bluzy i fartuchy z nadrukiem'],
      plus='Intensywny kolor, elastyczny nadruk, rabaty ilościowe dla firm i drużyn.', rx=r'flex'),
 dict(t='Druk cyfrowy', m='Xerox C75 z finiszerem · do SRA3', img='img/site/pracownia/cyfrowy.jpg',
      how='Laserowa maszyna produkcyjna drukuje w kolorze i cz-b na papierach do 300 g. Finiszer zszywa, składa i robi broszury – jak ten katalog.',
      mat='papiery kredowe, offsetowe i ozdobne, karton, papiery samoprzylepne',
      use=['prace dyplomowe i magisterskie', 'zaproszenia, kartki, podziękowania', 'wizytówki, ulotki, menu, cenniki', 'broszury, katalogi, dyplomy, plakaty A3'],
      plus='Krótkie nakłady od 1 sztuki, gotowe od ręki; wizytówki możemy uszlachetnić lakierem UV.', rx=r'Xerox'),
 dict(t='Druk 3D', m='Drukarki Bambu Lab H2C, X1C, A2L, A1 mini', img='img/realizacje/druk-3d-wazon.jpg',
      how='Drukarka FDM buduje przedmiot warstwa po warstwie z roztopionego filamentu. Automatyczna zmiana materiału pozwala drukować kilka kolorów w jednym wydruku.',
      mat='PLA, PET-G, ASA, ABS, PLA-CF, TPU (elastyczny)',
      use=['części zamienne, uchwyty, prototypy', 'figurki, dioramy, kalendarz adwentowy', 'breloki i gadżety z logo', 'litofanie – lampki ze zdjęciem'],
      plus='Wycena z pliku od ręki na aiprints.pl/druk-3d, druk wielokolorowy, wytrzymałe materiały techniczne.', rx=r'Bambu'),
 dict(t='Fotografia i film', m='Sony A7R V 61 Mpx · obiektywy G Master · dron', img='img/portfolio/sesja-02.jpg',
      how='Robimy zdjęcia w studiu i plenerze, obrabiamy je na skalibrowanym monitorze i od razu drukujemy na naszych maszynach. Montujemy też filmy z wakacji i rolki.',
      mat='zdjęcia do dokumentów, portrety, sesje, packshoty, wnętrza, zdjęcia z drona, montaż filmów',
      use=['zdjęcia do dowodu i paszportu od ręki', 'sesje rodzinne i plenerowe', 'zdjęcia produktów i lokali', 'montaż filmu z wakacji z lektorem'],
      plus='Zdjęcie i wydruk w jednym miejscu – odbitka, fine art, płótno albo fotopanel.', rx=r'Studio|Sony|Mac Studio', cats=['sesje-i-zdjecia', 'odbitki-zdjec']),
]
def tech(t):
    ps = mach_prods(t['rx'], 7, t.get('cats'))
    ex = ''.join(f'<li><span>{E(short(p["name"], 44))}</span><b>{E(price_of(p))}</b></li>' for p in ps)
    return f'''<div class="tech"><img src="{thumb(t['img'], 620, 62 / 112)}" class="tph">
<div class="ttx"><p class="eyebrow">{E(t['m'])}</p><h3 class="h3t">{E(t['t'])}</h3>
<p class="tp"><b>Jak to działa.</b> {E(t['how'])}</p>
<p class="tp"><b>Materiały:</b> {E(t['mat'])}.</p>
<p class="tp"><b>Co robimy:</b> {E('; '.join(t['use']))}.</p>
<p class="tp plus">{E(t['plus'])}</p>
{f'<ul class="tex">{ex}</ul>' if ex else ''}</div></div>'''
page(f'''<p class="eyebrow">Techniki i maszyny</p>
<h2 class="h2">Na czym <em>to robimy</em></h2>
<p class="lead">Każdy produkt z katalogu powstaje na konkretnej maszynie w naszej pracowni. Na kolejnych stronach opisujemy techniki: jak działają, na jakich materiałach i do czego się nadają – z przykładami i cenami ze sklepu.</p>
<table class="mt">
<tr><th>Maszyna</th><th>Technika</th><th>Format / możliwości</th></tr>
<tr><td>Laser xTool X1 (CO₂, dioda 20 W, UV 5 W), laser MOPA 60 W, przystawka RA3</td><td>grawer, cięcie, znakowanie metalu, grawer 3D w krysztale</td><td>płaskie elementy i przedmioty obłe</td></tr>
<tr><td>Drukarka UV GoArt A3</td><td>druk UV na przedmiotach, naklejki UV DTF</td><td>do A3, CMYK + biały + lakier, druk dookoła</td></tr>
<tr><td>HP Latex 375 + RIP Caldera</td><td>druk wielkoformatowy</td><td>szerokość do 1,6 m</td></tr>
<tr><td>Ploter tnący Summa S3 z OPOS</td><td>cięcie folii, naklejki po obrysie, flex</td><td>rolka, cięcie po znacznikach</td></tr>
<tr><td>Epson SureColor P9500 + RIP Mirage + EIZO CG319X</td><td>fine art, giclée, Digigraphie®</td><td>do 44", 12 kolorów pigmentowych</td></tr>
<tr><td>Epson SureLab D1000</td><td>odbitki fotograficzne</td><td>10×15 – 20×30 cm</td></tr>
<tr><td>Epson SureColor F500 + prasy</td><td>sublimacja</td><td>druk do 24", prasa do 60×40 cm</td></tr>
<tr><td>Prasa termotransferowa</td><td>nadruk folią flex</td><td>koszulki, bluzy, fartuchy</td></tr>
<tr><td>Xerox C75 z finiszerem</td><td>druk cyfrowy, broszury</td><td>do SRA3, papier do 300 g</td></tr>
<tr><td>Bambu Lab H2C, X1C, A2L, A1 mini</td><td>druk 3D FDM, wielokolorowy</td><td>PLA, PET-G, ASA, ABS, PLA-CF, TPU</td></tr>
<tr><td>Sony A7R V + G Master, dron</td><td>fotografia, film</td><td>61 Mpx, studio i plener</td></tr>
</table>''')
for i in range(0, len(TECH), 2):
    page(f'<p class="eyebrow">Techniki i maszyny</p>' + ''.join(tech(t) for t in TECH[i:i + 2]), 'techp')
TECH_START = 3

# 4. produkty – kategorie w kolejności sklepu, karty 3 × 4, kategoria może zacząć się w połowie strony
CN = cat['cats']
ROWH, HEADH, PAGEH = 80, 27, 268   # mm: rząd kart, nagłówek kategorii, wysokość treści strony
def card(p):
    real = '<span class="real">Zdjęcie z realizacji</span>' if p.get('real') else ''
    tr = tiers_of(p)
    sp = spec(p)
    return f'''<div class="pc"><div class="pi"><img src="{thumb(p['img'], 760, 1.2)}">{real}</div>
<b>{E(p['name'])}</b><span class="v">{E(short(p.get('variants'), 70))}</span>
{f'<span class="m">{E(short(sp["mat"], 120))}</span>' if sp.get('mat') else ''}<span class="p">{E(price_of(p))}{f' <small>{E(tr)}</small>' if tr else ''}</span><span class="u">aiprints.pl/{E(p['slug'])}</span></div>'''
def card_big(p):
    real = '<span class="real">Zdjęcie z realizacji</span>' if p.get('real') else ''
    tl = p.get('tiers') or []
    pl = ''
    if tl:
        shown = tl[:6]
        pl = '<ul class="vl">' + ''.join(f'<li><span>{E(short(t["k"], 60))}</span><b>{E(zl(t["p"]))}</b></li>' for t in shown) + '</ul>'
        if len(tl) > 6: pl += f'<p class="vm">i jeszcze {len(tl) - 6} wariantów – pełny cennik na stronie produktu</p>'
    tr = tiers_of(p)
    sp = spec(p)
    if sp.get('tech2'): sp['tech'] += ' ' + sp['tech2']
    # ile tekstu się zmieści (mm): nazwa, cena, warianty, cennik, potem akapity wg ważności: wykonanie > materiał > pielęgnacja
    ln = lambda t, cpl: -(-len(t) // cpl)
    vt = short(p.get('variants'), 260) if p.get('variants') else ''
    used = 2.6 + ln(p['name'], 44) * 5.2 + 5.5 + ln(vt, 84) * 3.6 + (-(-min(len(tl), 6) // 2)) * 3.5 + (3 if len(tl) > 6 else 0)
    keep = set()
    for k in ('tech', 'mat', 'care'):
        if sp.get(k):
            h = ln(sp[k] + 'Trwałość i pielęgnacja. ', 88) * 3.3 + 1.3
            if used + h <= 54: keep.add(k); used += h
    tech = ''.join(f'<p class="tq"><b>{lab}.</b> {E(sp[k])}</p>' for k, lab in (('mat', 'Materiał'), ('tech', 'Wykonanie'), ('care', 'Trwałość i pielęgnacja')) if k in keep)
    ex = ''
    gal = [g for g in (p.get('gallery') or []) if g != p['img']][:2]
    gl = ''.join(f'<img src="{thumb(g, 400, 4 / 3)}">' for g in gal)
    return f'''<div class="bc"><div class="bci"><div class="pi"><img src="{thumb(p['img'], 1000, 4 / 3)}">{real}</div>{f'<div class="bcg">{gl}</div>' if gl else ''}</div>
<div class="bct"><i class="sub">{E(p.get('sub') or '')}</i><h4>{E(p['name'])}</h4>
<p class="bp">{E(price_of(p))}{f' <small>· {E(tr)}</small>' if tr else ''}<span class="u">aiprints.pl/{E(p['slug'])}</span></p>
{f'<p class="bv">{E(short(p.get("variants"), 260))}</p>' if p.get('variants') else ''}{pl}{ex}{tech}</div></div>'''
if DUZY: ROWH = 65
toc = []
cur, used = [], 0
def flush():
    global cur, used
    if cur: page(''.join(cur), 'prod')
    cur, used = [], 0
for c in CN:
    if c['slug'] == 'na-swieta': continue
    subs = c.get('subs') or []
    items = sorted([p for p in prods if p['cat'] == c['slug']], key=lambda p: (subs.index(p['sub']) if p.get('sub') in subs else 99, -(p.get('score') or 0)))
    if not items: continue
    if used + HEADH + ROWH > PAGEH: flush()
    toc.append((c['name'], len(pages) + 1, len(items)))
    cur.append(f'<div class="ch" style="--c:{c.get("color") or "#c8146e"}"><p class="eyebrow">Katalog · {len(items)} produktów</p><h2 class="h2c">{E(c["name"])}</h2><p class="lead sm">{E(c.get("lead"))}</p></div>')
    used += HEADH
    rows = [items[i:i + 1] for i in range(0, len(items), 1)] if DUZY else [items[i:i + 3] for i in range(0, len(items), 3)]
    for r in rows:
        if used + ROWH > PAGEH:
            flush(); cur.append(f'<p class="eyebrow cont">{E(c["name"])} (cd.)</p>'); used += 6
        cur.append(card_big(r[0]) if DUZY else f'<div class="pgrid">{"".join(card(p) for p in r)}</div>'); used += ROWH
flush()

# 5. realizacje – dopełnienie do wielokrotności 4 (min. 1 strona)
def real_page(ch, first):
    return (('<p class="eyebrow">Realizacje</p><h2 class="h2">Zdjęcia z <em>naszych zleceń</em></h2>' if first else '<p class="eyebrow">Realizacje (cd.)</p>')
            + f'<div class="rgrid">{"".join(f"<figure><img src=\"{thumb(r["f"], 640, 1)}\"><figcaption>{E(r["t"])}</figcaption></figure>" for r in ch)}</div>')
# strony: okładka + treść + realizacje + „jak zamówić” + tylna okładka
fixed_after = 2
need = (-(len(pages) + fixed_after + 1)) % 4 + 1
rr = REAL[:]
for k in range(need):
    ch = rr[k * 9:(k + 1) * 9]
    if ch: page(real_page(ch, k == 0))
    else: page('<p class="eyebrow">Notatki</p><div class="notes"></div>')
toc.append(('Realizacje', len(pages) - need + 1, None))

# 6. jak zamówić + kontakt
import segno
for nm, url in (('qr1', 'https://aiprints.pl/sklep?utm_source=katalog&utm_medium=druk'), ('qr2', 'https://aiprints.pl/kontakt?utm_source=katalog&utm_medium=druk')):
    segno.make(url, error='m').save(f'{W}/{nm}.svg', scale=6, dark='#141210', light=None, border=0)
toc.append(('Jak zamówić, dostawa, kontakt', len(pages) + 1, None))
page(f'''<p class="eyebrow">Zamówienia, dostawa, kontakt</p><h2 class="h2">Jak <em>zamówić</em></h2>
<div class="steps">{''.join(f'<div><span>{i}</span><b>{t}</b><p>{d}</p></div>' for i, (t, d) in enumerate([
 ('Wybierz', 'Produkt w sklepie aiprints.pl (adres jest pod każdym produktem w katalogu) albo zapytaj o wycenę – mailem, telefonicznie lub w pracowni.'),
 ('Personalizuj', 'Dodaj zdjęcie, imię, logo lub plik. Przy produktach personalizowanych wysyłamy projekt do akceptacji.'),
 ('Produkcja', 'Wykonujemy na naszych maszynach i sprawdzamy każdy egzemplarz przed wysyłką.'),
 ('Odbiór lub wysyłka', 'Paczkomat InPost 5 zł, kurier DPD 19,99 zł, odbiór w Chorzowie 0 zł. Od 149 zł dostawa gratis.')], 1))}</div>
<div class="two mt">
 <div class="contact"><h3 class="h3">Kontakt</h3>
  <p><b>AiPrints.pl – Artur Dombrowski</b><br>ul. Okrężna 98B, 41-500 Chorzów<br>NIP 6262579694</p>
  <p>tel. <b>609 040 274</b><br>kontakt@aiprints.pl – zamówienia i pytania<br>firmy@aiprints.pl – firmy i współpraca<br>www.aiprints.pl</p>
  <p>Płatności online: BLIK, karta, Apple Pay, Google Pay. Dla firm faktura VAT i przelew.</p>
  <p>Przerwa w pracowni: 21 grudnia – 7 stycznia.</p></div>
 <div class="qrs"><div><img src="{W}/qr1.svg"><span>Sklep online<br><b>aiprints.pl/sklep</b></span></div><div><img src="{W}/qr2.svg"><span>Zapytaj o wycenę<br><b>aiprints.pl/kontakt</b></span></div></div>
</div>
<p class="note">Katalog ma charakter informacyjny i nie stanowi oferty w rozumieniu Kodeksu cywilnego. Ceny regularne brutto (z VAT 23%) według stanu na {DATA}; obowiązują ceny podane w sklepie w chwili zamówienia – aktualne promocje znajdziesz na aiprints.pl. Zdjęcia oznaczone „Zdjęcie z realizacji” pochodzą z naszych zleceń (publikowane za zgodą klientów); pozostałe zdjęcia produktów są poglądowe (także wizualizacje).</p>''')

# 7. tylna okładka
back = ['img/site/pracownia/uv.jpg', 'img/site/pracownia/laser.jpg', 'img/site/pracownia/odbitki.jpg']
page(f'''<div class="cov back">
 <div class="cov-txt">
  <img src="{B}/public/img/logo-white.svg" class="cov-logo">
  <h2 class="cov-h sm">Masz pomysł?<br><em>Zrobimy go u nas.</em></h2>
  <p class="cov-lead">Napisz, zadzwoń albo wpadnij do pracowni – doradzimy materiał i technikę, przygotujemy projekt i wycenę.</p>
  <div class="bstrip">{''.join(f'<img src="{thumb(x, 600, 0.8)}">' for x in back)}</div>
  <p class="bk"><b>609 040 274</b><br>kontakt@aiprints.pl<br>ul. Okrężna 98B, 41-500 Chorzów<br><b>aiprints.pl</b></p>
 </div></div>''', 'dark nonum')
assert len(pages) % 4 == 0, len(pages)

# spis treści
TOCH = ''.join(f'<div><span>{E(n)}{f" <i>({c})</i>" if c else ""}</span><b>{pg}</b></div>' for n, pg, c in [('Techniki i maszyny', TECH_START, None)] + toc)
pages[1] = (pages[1][0].replace('@@TOC@@', TOCH), pages[1][1])
TOCROWS = -(-(len(toc) + 1) // 2)

# ————————————————— HTML —————————————————
NM = B + '/node_modules/@fontsource'
LAT = 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2212'
EXT = 'U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+1E00-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2C60-2C7F,U+A720-A7FF'
FONTS = ''.join(f"@font-face{{font-family:'{fam}';font-weight:{w};src:url('file://{f}');unicode-range:{u}}}" for fam, w, f, u in [
    ('Inter Tight', '100 900', B + '/node_modules/@fontsource-variable/inter-tight/files/inter-tight-latin-wght-normal.woff2', LAT),
    ('Inter Tight', '100 900', B + '/node_modules/@fontsource-variable/inter-tight/files/inter-tight-latin-ext-wght-normal.woff2', EXT),
    ('Instrument Serif', '400', NM + '/instrument-serif/files/instrument-serif-latin-400-normal.woff2', LAT),
    ('Instrument Serif', '400', NM + '/instrument-serif/files/instrument-serif-latin-ext-400-normal.woff2', EXT)])
CSS = FONTS + '''
@page{size:213mm 303mm;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{font-family:"Inter Tight",sans-serif;color:#141210;background:#fff}
.sheet{width:213mm;height:303mm;position:relative;overflow:hidden;page-break-after:always;background:#f6f4f0}
.sheet.dark{background:#141210;color:#fff}
.trim{position:absolute;top:3mm;width:210mm;height:297mm}
.sheet.r .trim{left:0}.sheet.l .trim{left:3mm}
.page{position:absolute;inset:0;padding:14mm 13mm 17mm}
.sheet.r .page{padding-left:16mm}.sheet.l .page{padding-right:16mm}
.pn{position:absolute;bottom:8mm;left:16mm;right:16mm;display:flex;justify-content:space-between;font-size:7pt;color:#8a857d}
.sheet.l .pn{flex-direction:row-reverse}
em{font-style:normal;color:#c8146e}
.eyebrow{font-size:7pt;letter-spacing:.2em;text-transform:uppercase;color:#c8146e;font-weight:600}
.eyebrow.light{color:#ff7ab8;margin-top:7mm}.eyebrow.cont{margin-bottom:3mm;height:3mm}
.h2{font-family:"Instrument Serif",serif;font-weight:400;font-size:36pt;line-height:.95;margin:2mm 0 5mm}
.h3{font-family:"Instrument Serif",serif;font-weight:400;font-size:20pt;margin:7mm 0 3mm}
.lead{font-size:10pt;line-height:1.5;color:#4d4943}.lead.sm{font-size:8.6pt;line-height:1.4;margin:0 0 3mm;max-width:165mm}
.note{font-size:7pt;line-height:1.45;color:#8a857d;margin-top:6mm}
.two{display:grid;grid-template-columns:1.15fr 1fr;gap:8mm;align-items:start}.two.mt{margin-top:8mm}
.ph{width:100%;border-radius:3mm;display:block}
.ticks{list-style:none;margin-top:5mm;display:grid;gap:2.4mm;font-size:8.8pt;line-height:1.45;color:#3a3732}
.ticks li{padding-left:5mm;position:relative}.ticks li:before{content:"";position:absolute;left:0;top:1.5mm;width:2mm;height:2mm;border-radius:50%;background:#c8146e}
.toc{display:grid;grid-template-columns:1fr 1fr;grid-template-rows:repeat(@@TR@@,auto);grid-auto-flow:column;gap:0 8mm;font-size:9pt}
.toc div{display:flex;justify-content:space-between;border-bottom:.2mm solid #ddd7ce;padding:1.9mm 0}.toc i{font-style:normal;color:#8a857d;font-size:7.5pt}.toc b{color:#c8146e}
table.mt{width:100%;border-collapse:collapse;margin-top:6mm;font-size:8.4pt}
table.mt th{text-align:left;font-size:7pt;letter-spacing:.12em;text-transform:uppercase;color:#8a857d;padding:2mm 2mm 2mm 0;border-bottom:.3mm solid #141210}
table.mt td{padding:2.6mm 3mm 2.6mm 0;border-bottom:.2mm solid #ddd7ce;vertical-align:top;line-height:1.35}table.mt td:first-child{font-weight:600;width:36%}
.tech{display:grid;grid-template-columns:62mm 1fr;gap:6mm;height:124mm;margin-top:4mm;padding-bottom:4mm;border-bottom:.2mm solid #ddd7ce}
.tech:last-child{border-bottom:0}
.tph{width:62mm;height:112mm;object-fit:cover;border-radius:3mm;display:block}
.h3t{font-family:"Instrument Serif",serif;font-weight:400;font-size:21pt;line-height:1;margin:1.5mm 0 2.5mm}
.tp{font-size:8.2pt;line-height:1.45;color:#3a3732;margin-bottom:1.6mm}.tp.plus{color:#141210;font-weight:600}
.tex{list-style:none;margin-top:2mm;border-top:.2mm solid #ddd7ce}
.tex li{display:flex;justify-content:space-between;gap:3mm;font-size:7.6pt;padding:1.2mm 0;border-bottom:.2mm dotted #d2ccc2}.tex b{white-space:nowrap}
.ch{border-left:1.6mm solid var(--c);padding-left:4mm;height:24mm;margin-bottom:3mm;overflow:hidden}
.h2c{font-family:"Instrument Serif",serif;font-weight:400;font-size:24pt;line-height:1;margin:.6mm 0 1mm}
.ch .lead.sm{max-height:8mm;overflow:hidden}
.cov-tom{display:inline-block;margin-top:5mm;padding:1.6mm 4mm;border:.3mm solid #c8146e;border-radius:5mm;color:#fff;font-size:10pt;font-weight:600}
.pgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:0 4.5mm;height:80mm}
.pi{position:relative;aspect-ratio:1.2;border-radius:2.2mm;overflow:hidden;background:#e9e5de}.pi img{width:100%;height:100%;object-fit:cover;display:block}
.real{position:absolute;left:1.5mm;top:1.5mm;background:#c8146e;color:#fff;font-size:5.6pt;font-weight:700;padding:.6mm 1.6mm;border-radius:5mm}
.pc{overflow:hidden;height:77mm}
.pc .m{display:block;font-size:6pt;line-height:1.3;color:#3a3732;margin-top:.6mm;max-height:5.5mm;overflow:hidden}
.pc .sub{display:block;font-style:normal;font-size:5.8pt;letter-spacing:.12em;text-transform:uppercase;color:#8a857d;margin-top:1.4mm}
.pc b{display:block;font-size:8.1pt;line-height:1.2;margin-top:1.4mm;max-height:6.6mm;overflow:hidden}
.pc .v{display:block;font-size:6.3pt;line-height:1.3;color:#6b665e;margin-top:.6mm;max-height:2.9mm;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}
.pc .p{display:block;font-size:8.6pt;font-weight:700;margin-top:.8mm;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.pc .p small{font-size:5.8pt;font-weight:400;color:#6b665e}
.pc .tr{display:block;font-size:5.8pt;color:#6b665e;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pc .u{display:block;font-size:5.6pt;color:#c8146e;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.bc{display:grid;grid-template-columns:86mm 1fr;gap:6mm;height:61mm;margin-bottom:4mm;overflow:hidden}
.bci .pi{aspect-ratio:4/3}.bcg{display:none}
.bct{overflow:hidden;height:61mm}
.bct h4{font-size:11.5pt;line-height:1.2;margin:.6mm 0 1mm;font-weight:700}
.bp{font-size:10.5pt;font-weight:700;color:#c8146e}.bp small{font-size:7pt;font-weight:500;color:#6b665e}
.bv{font-size:7.6pt;line-height:1.38;color:#4d4943;margin-top:1.2mm}
.vl{list-style:none;margin-top:1.4mm;columns:2;column-gap:4mm}.vl li{display:flex;justify-content:space-between;gap:2mm;font-size:6.9pt;padding:.5mm 0;border-bottom:.2mm dotted #d2ccc2;break-inside:avoid}.vl b{white-space:nowrap}
.vm{font-size:6.4pt;color:#8a857d;margin-top:.6mm}
.tq{font-size:6.9pt;line-height:1.36;color:#55514b;margin-top:1.2mm}.tq b{color:#141210}
.bp{display:flex;align-items:baseline;gap:2mm}.bp .u{margin-left:auto;font-size:6.6pt;font-weight:500;white-space:nowrap}
.rgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:4mm}.rgrid img{width:100%;aspect-ratio:1;object-fit:cover;border-radius:2.5mm;display:block}
.rgrid figcaption{font-size:6.4pt;line-height:1.35;color:#6b665e;margin-top:1mm;height:7mm;overflow:hidden}
.steps{display:grid;grid-template-columns:repeat(4,1fr);gap:3.5mm}.steps div{background:#fff;border:.2mm solid #e5e1da;border-radius:3mm;padding:4mm}
.steps span{font-family:"Instrument Serif",serif;font-size:24pt;color:#c8146e;line-height:1}.steps b{display:block;font-size:9.5pt;margin-top:1.5mm}.steps p{font-size:7.6pt;line-height:1.45;color:#6b665e;margin-top:1mm}
.contact p{font-size:9pt;line-height:1.55;margin-bottom:3mm;color:#3a3732}
.qrs{display:grid;grid-template-columns:1fr 1fr;gap:5mm;margin-top:14mm}.qrs div{text-align:center}.qrs img{width:34mm;height:34mm}.qrs span{display:block;font-size:8pt;margin-top:2mm;color:#55514b}
.notes{position:absolute;left:16mm;right:16mm;top:26mm;bottom:22mm;background:repeating-linear-gradient(#f6f4f0 0 9.6mm,#d9d4cc 9.6mm 9.8mm)}
.cov{position:absolute;inset:-3mm;display:flex;flex-direction:column}
.cov-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:1.5mm;height:150mm}
.cov-grid img{width:100%;height:100%;object-fit:cover;display:block;min-height:0}
.cov-txt{padding:9mm 16mm 0 19mm;flex:1;display:flex;flex-direction:column}
.cov-logo{height:10mm;width:auto;align-self:flex-start}
.cov-h{font-family:"Instrument Serif",serif;font-weight:400;font-size:40pt;line-height:.95;margin-top:3mm}.cov-h em{color:#ff7ab8}.cov-h.sm{font-size:44pt;margin-top:12mm}
.cov-lead{font-size:9.6pt;line-height:1.55;color:#c9c4bb;margin-top:5mm;max-width:160mm}
.cov-foot{margin-top:auto;margin-bottom:20mm;font-size:8pt;color:#c9c4bb}.cov-foot b{color:#fff}
.back .cov-txt{padding:26mm 19mm 0 16mm}
.bstrip{display:grid;grid-template-columns:repeat(3,1fr);gap:3mm;margin-top:12mm}.bstrip img{width:100%;border-radius:2.5mm;display:block}
.bk{margin-top:12mm;font-size:13pt;line-height:1.6;color:#c9c4bb}.bk b{color:#fff}
'''
out = []
for i, (body, cls) in enumerate(pages, 1):
    side = 'r' if i % 2 else 'l'
    foot = '' if 'nonum' in cls else f'<div class="pn"><span>AiPrints.pl · Katalog produktów {TODAY.year}/{TODAY.year + 1}{f' · tom {TOM}' if DUZY else ''}</span><span>{i}</span></div>'
    out.append(f'<section class="sheet {side} {cls}"><div class="trim"><div class="page">{body}</div>{foot}</div></section>')
HT = W + '/katalog.html'
open(HT, 'w', encoding='utf-8').write(f'<!doctype html><html lang="pl"><head><meta charset="utf-8"><style>{CSS.replace('@@TR@@', str(TOCROWS))}</style></head><body>{"".join(out)}</body></html>')
print('stron', len(pages), 'produktów', len(prods), 'html', HT)

# ————————————————— PDF (Playwright) —————————————————
JS = r'''
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://'+process.argv[2],{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
const over=await p.evaluate(()=>[...document.querySelectorAll('.page')].map((s,i)=>{const r=s.getBoundingClientRect();return [...s.querySelectorAll('*')].some(e=>{const q=e.getBoundingClientRect();return q.height>0&&q.bottom>r.bottom-14*3.78+0.5&&!e.closest('.cov')})?i+1:0}).filter(Boolean));
if(over.length)console.log('UWAGA – treść w dolnym marginesie / poza stroną:',over.join(', '));
await p.evaluate(()=>{for(const e of document.querySelectorAll('.bct')){let q;
 while(e.scrollHeight>e.clientHeight+1&&(q=[...e.querySelectorAll('.tq')].pop()))q.remove();
 while(e.scrollHeight>e.clientHeight+1&&(q=[...e.querySelectorAll('.vl li')].pop()))q.remove();}});
const clip=await p.evaluate(()=>[...document.querySelectorAll('.bct,.pc')].filter(e=>e.scrollHeight>e.clientHeight+1).map(e=>(e.querySelector('h4,b')||{}).textContent));
if(clip.length)console.log('UWAGA – ucięty tekst karty:',clip.length,clip.slice(0,12).join(' | '));
await p.pdf({path:process.argv[3],printBackground:true,preferCSSPageSize:true});await b.close();})();
'''
open(W + '/r.cjs', 'w').write(JS)
RAW = W + '/raw.pdf'
subprocess.run(['node', W + '/r.cjs', HT, RAW], check=True, cwd=B)

# ————————————————— spad, TrimBox, wersja bez spadu, impozycja SRA3 —————————————————
from pypdf import PdfReader, PdfWriter, Transformation
from pypdf.generic import RectangleObject
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
r = PdfReader(RAW); n = len(r.pages)
TW, TH, BL = 210 * mm, 297 * mm, 3 * mm
def trim_of(i): return (0 if i % 2 == 0 else BL, BL)   # strona 1 = prawa (spad z prawej), strona 2 = lewa (spad z lewej)
w1 = PdfWriter(); w2 = PdfWriter()
for i, pg in enumerate(r.pages):
    x, y = trim_of(i)
    w1.add_page(pg); q = w1.pages[-1]; q.trimbox = RectangleObject([x, y, x + TW, y + TH]); q.bleedbox = q.mediabox
for i, pg in enumerate(PdfReader(RAW).pages):
    x, y = trim_of(i)
    w2.add_page(pg); q = w2.pages[-1]; box = RectangleObject([x, y, x + TW, y + TH]); q.mediabox = box; q.cropbox = box; q.trimbox = box
F1 = OUTD + f'/{PFX}-strony-ze-spadem.pdf'; F2 = OUTD + f'/{PFX}-strony-bez-spadu.pdf'
for wr, f in ((w1, F1), (w2, F2)):
    wr.compress_identical_objects(remove_duplicates=True, remove_unreferenced=True); wr.write(f)

# impozycja: arkusz s – przód [n-1-2s | 2s], tył [2s+1 | n-2-2s] (indeksy od 0; lewa | prawa)
SW, SH = 450 * mm, 320 * mm
ox, oy = (SW - 2 * TW) / 2, (SH - TH) / 2
sides = []
for s in range(n // 4): sides += [(n - 1 - 2 * s, 2 * s, s + 1, 'przód'), (2 * s + 1, n - 2 - 2 * s, s + 1, 'tył')]
w3 = PdfWriter()
for L, R, s, side in sides:
    buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(SW, SH))
    c.setStrokeColorRGB(0, 0, 0); c.setLineWidth(0.25); g, ln = 3 * mm, 6 * mm
    for x in (ox, ox + 2 * TW):
        for y in (oy, oy + TH):
            sx = -1 if x == ox else 1; sy = -1 if y == oy else 1
            c.line(x + sx * g, y, x + sx * (g + ln), y); c.line(x, y + sy * g, x, y + sy * (g + ln))
    c.setDash(2, 2); c.line(ox + TW, oy - g, ox + TW, oy - g - ln); c.line(ox + TW, oy + TH + g, ox + TW, oy + TH + g + ln); c.setDash()
    c.setFont('Helvetica', 6.5); c.setFillColorRGB(.3, .3, .3)
    c.drawString(ox, oy - g - ln - 2.5 * mm, f'Katalog A4 AiPrints - arkusz {s}/{n // 4} {side} - str. {L + 1} | {R + 1} - ciac na A3 420x297, zlozyc na linii przerywanej, zszyc')
    c.showPage(); c.save(); buf.seek(0)
    base = PdfReader(buf).pages[0]
    for pi, x0 in ((L, ox - BL), (R, ox + TW)):  # lewa strona ma spad z lewej (mediabox 213 mm), prawa z prawej
        base.merge_transformed_page(r.pages[pi], Transformation().translate(x0, oy - BL))
    w3.add_page(base)
w3.compress_identical_objects(remove_duplicates=True, remove_unreferenced=True)
F3 = OUTD + f'/{PFX}-broszura-SRA3.pdf'; w3.write(F3)
for f in (F1, F2, F3): print(f, round(os.path.getsize(f) / 1e6, 1), 'MB')

# podgląd: rozkładówki stron bez spadu
with tempfile.TemporaryDirectory() as t:
    subprocess.run(['pdftoppm', '-r', '30', '-jpeg', F2, t + '/p'], check=True)
    fs = sorted(os.listdir(t)); ims = [Image.open(f'{t}/{f}').convert('RGB') for f in fs]
    pw, ph = ims[0].size
    spreads = [[None, ims[0]]] + [ims[i:i + 2] for i in range(1, n - 1, 2)] + [[ims[-1], None]]
    cols = 4; rows = -(-len(spreads) // cols); gap = 14
    sheet = Image.new('RGB', (cols * (2 * pw + gap) + gap, rows * (ph + gap) + gap), (210, 206, 200))
    for k, sp in enumerate(spreads):
        x = gap + (k % cols) * (2 * pw + gap); y = gap + (k // cols) * (ph + gap)
        for j, im in enumerate(sp):
            if im: sheet.paste(im, (x + j * pw, y))
    sheet.save(OUTD + f'/podglad-{PFX}-calosc.jpg', quality=85)
    subprocess.run(['pdftoppm', '-r', '70', '-jpeg', '-f', '1', '-l', '1', F2, OUTD + f'/podglad-{PFX}-okladka'], check=True)
print('podgląd', OUTD + f'/podglad-{PFX}-calosc.jpg')
