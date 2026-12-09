# Katalog „Fine art i Digigraphie®” – broszura A4 (16 stron) do druku na Xerox C75.
#   python3 tools/katalog_fineart.py [katalog_wyjściowy]      (domyślnie /mnt/project-files/katalog/)
# Dane: src/data/fineart-papers.js (opisy papierów, od ręki / na zamówienie), src/data/catalog.json (ceny regularne brutto),
#       teksty o Digigraphie® – własne, na podstawie broszury Epson „Digigraphie” (PL, 2008) i strony /druk-dla-artystow.
# Wynik (prefiks katalog-fineart):
#   -strony-ze-spadem.pdf          – strony A4 ze spadem 3 mm od zewnątrz (TrimBox) – do drukarni / SRA3,
#   -broszura-SRA3.pdf             – impozycja na SRA3 450×320 ze spadem i znacznikami cięcia: RĘCZNIE ciąć na A3, złożyć, zszyć,
#   -A4-do-finishera.pdf           – strony A4 z białym marginesem (Xerox nie drukuje do krawędzi) – sterownik: „Broszura” na A3 + finisher,
#   -A3-broszura-finisher.pdf      – to samo już złożone w arkusze A3 (2 strony na arkusz, kolejność broszury) – druk dwustronny,
#                                     obracanie wzdłuż krótszej krawędzi, finisher: złóż i zszyj (finisher C75 NIE przyjmuje SRA3),
#   podglad-katalog-fineart-*.jpg.
# Wymaga: playwright (node), pypdf, reportlab, segno, Pillow, pdftoppm; fonty z node_modules (npm install).
import json, os, re, sys, html, hashlib, subprocess, datetime, io, tempfile
from PIL import Image, ImageOps

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTD = sys.argv[1] if len(sys.argv) > 1 else '/mnt/project-files/katalog'
os.makedirs(OUTD, exist_ok=True)
W = tempfile.mkdtemp(prefix='kat-fa-'); os.makedirs(W + '/t')
PFX = 'katalog-fineart'
cat = json.load(open(B + '/src/data/catalog.json'))
BYS = {p['slug']: p for p in cat['products']}
PAPERS = json.loads(subprocess.run(['node', '-e', "import('./src/data/fineart-papers.js').then(m=>console.log(JSON.stringify(m.PAPERS)))"],
                                   cwd=B, capture_output=True, text=True, check=True).stdout)
E = lambda s: html.escape(str(s or ''))
TODAY = datetime.date.today()
MIES = ['stycznia', 'lutego', 'marca', 'kwietnia', 'maja', 'czerwca', 'lipca', 'sierpnia', 'września', 'października', 'listopada', 'grudnia']
DATA = f'{TODAY.day} {MIES[TODAY.month - 1]} {TODAY.year}'
zl = lambda v: (('%d' % v) if v == int(v) else ('%.2f' % v).replace('.', ',')) + ' zł'

def thumb(src, w=900, ratio=None, cen=(.5, .5)):
    f = B + '/public/' + src.lstrip('/')
    if not os.path.exists(f): return ''
    h = hashlib.md5(f'{src}{w}{ratio}{cen}'.encode()).hexdigest()[:12]; o = f'{W}/t/{h}.jpg'
    if not os.path.exists(o):
        im = ImageOps.exif_transpose(Image.open(f)).convert('RGB')
        if ratio: im = ImageOps.fit(im, (w, round(w / ratio)), Image.LANCZOS, centering=cen)
        else: im.thumbnail((w, w * 2), Image.LANCZOS)
        im.save(o, quality=88, optimize=True)
    return 't/' + os.path.basename(o)

def tiers(slug): return [(t['k'], t['p']) for t in (BYS.get(slug, {}).get('tiers') or [])]
def price(slug):
    p = BYS.get(slug)
    return re.sub(r'\s*\(.*\)$', '', p['priceText']) if p else ''

pages = []; toc = []
def page(body, cls='', title=None):
    pages.append((body, cls))
    if title: toc.append((title, len(pages)))

# ————— 1. okładka —————
page(f'''<div class="cov">
 <img class="cov-ph" src="{thumb('img/hf/digigraphie-edycja-1.jpg', 1400, 216 / 170, (.45, .5))}">
 <div class="cov-txt">
  <img src="{B}/public/img/logo-white.svg" class="cov-logo">
  <p class="eyebrow light">Katalog fine art · {TODAY.year}/{TODAY.year + 1}</p>
  <h1 class="cov-h">Druk fine art<br>i <em>Digigraphie®</em></h1>
  <p class="cov-lead">Druk pigmentowy giclée na papierach bawełnianych Hahnemühle i Canson, limitowane edycje Digigraphie® by Epson, reprodukcje obrazów i grafik. Epson SureColor P9500, kolor ustawiany na monitorze EIZO, wydruk próbny przed każdą edycją.</p>
  <div class="cov-foot"><b>AiPrints.pl</b> · pracownia w Chorzowie, ul. Okrężna 98B · tel. 609 040 274 · <b>aiprints.pl/druk-dla-artystow</b></div>
 </div></div>''', 'dark nonum')

# ————— 2. wstęp + spis treści —————
page(f'''<p class="eyebrow">Dla artystów, fotografów i galerii</p>
<h2 class="h2">Wydruk, który <em>zostaje na lata</em>.</h2>
<div class="two">
 <div><p class="lead">Fine art to druk na papierach muzealnych – zwykle bawełnianych, bez kwasu i bez ligniny – tuszami pigmentowymi, które nie płowieją jak zwykłe barwniki. Tak powstają odbitki na wystawę, reprodukcje obrazów i limitowane edycje dla kolekcjonerów.</p>
 <ul class="ticks">
  <li><b>Epson SureColor P9500</b> – do 112 cm szerokości, 12 tuszów pigmentowych UltraChrome.</li>
  <li><b>EIZO ColorEdge CG319X</b> – kolor oceniany na monitorze referencyjnym z profilem papieru.</li>
  <li><b>10 papierów</b> – Hahnemühle, Canson Infinity, Epson, ImPrime; część od ręki w pracowni.</li>
  <li><b>Wydruk próbny</b> przed każdą edycją – drukujemy całość dopiero po Twojej akceptacji.</li>
  <li><b>Digigraphie®</b> – certyfikowane edycje: numer, podpis, tłoczona pieczęć i certyfikat.</li>
 </ul></div>
 <img src="{thumb('img/hf/druk-dla-artystow-1.jpg', 900, 0.8)}" class="ph">
</div>
<h3 class="h3">W katalogu</h3>
<div class="toc">@@TOC@@</div>''')

# ————— 3. giclée i druk pigmentowy —————
page(f'''<p class="eyebrow">Giclée i druk pigmentowy</p>
<h2 class="h2">Skąd się wziął <em>fine art</em>?</h2>
<div class="two">
 <div>
  <p class="tx">Pierwsze artystyczne wydruki atramentowe powstawały na początku lat 90. w amerykańskim studiu Nash Editions. Kierownik pracowni, Jack Duganne, szukał dla nich nazwy, która nie kojarzyłaby się z biurową drukarką. Sięgnął po francuski: od <i>jet d'encre</i> (strumień atramentu) i <i>gicleur</i> (dysza, natrysk) wyszło <b>giclée</b> – „rozpylanie”. Nazwa przyjęła się na całym świecie i do dziś oznacza wysokiej jakości druk artystyczny.</p>
  <p class="tx">W Europie artyści i laboratoria szukali podobnego, ale ściśle określonego znaku jakości. W 2003 roku Epson zarejestrował markę <b>Digigraphie®</b> – standard dla limitowanych edycji drukowanych na sprzęcie i tuszach Epson (więcej na stronach 12–13).</p>
  <h3 class="h3s">Pigment, a nie barwnik</h3>
  <p class="tx">Zwykłe drukarki i automaty fotograficzne drukują barwnikami, które rozpuszczają się w papierze i z czasem bledną na świetle. Tusz pigmentowy to drobne cząstki koloru osadzone na powierzchni papieru – znacznie odporniejsze na światło, wilgoć i czas. Na papierze bawełnianym, bez kwasu i bez rozjaśniaczy optycznych, taki wydruk zachowuje kolor przez dziesięciolecia.</p>
 </div>
 <div>
  <img src="{thumb('img/hf/fine-art-william-turner-1.jpg', 800, 0.85)}" class="ph">
  <table class="kv mt">
   <tr><td>Giclée</td><td>potoczna nazwa druku artystycznego tuszami pigmentowymi na papierze muzealnym</td></tr>
   <tr><td>Fine art</td><td>wydruk o jakości wystawowej – papier, tusz i kolor dobrane pod trwałość</td></tr>
   <tr><td>Digigraphie®</td><td>certyfikowany przez Epson standard limitowanych, numerowanych edycji</td></tr>
   <tr><td>Papier bawełniany</td><td>100% włókna bawełny, pH obojętne – nie żółknie i nie kruszeje</td></tr>
  </table>
 </div>
</div>
<h3 class="h3">Fine art a zwykły wydruk</h3>
<table class="cmp3"><tr><th></th><th>Zwykły wydruk / automat</th><th>Fine art (giclée)</th></tr>{''.join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in [
 ('Tusz', 'barwnikowy albo termosublimacja – 3–4 kolory', '12 tuszów pigmentowych Epson UltraChrome'),
 ('Papier', 'fotograficzny z warstwą RC (plastik) albo zwykły powlekany', 'bawełniany lub alfa-celulozowy, bez kwasu i ligniny'),
 ('Kolor', 'ustawienia fabryczne, jednakowe dla każdego pliku', 'profil ICC papieru, soft proof na EIZO, wydruk próbny'),
 ('Trwałość', 'kilka–kilkanaście lat w świetle dziennym', 'dziesięciolecia; w oprawie muzealnej znacznie dłużej'),
 ('Wartość', 'odbitka do albumu', 'praca na wystawę, do kolekcji, numerowana edycja')])}</table>''', title='Giclée i druk pigmentowy')

# ————— 4. sprzęt —————
page(f'''<p class="eyebrow">Sprzęt</p>
<h2 class="h2">Na czym <em>drukujemy</em></h2>
<div class="gear">
 <img src="{thumb('img/hf/fine-art-epson-cotton-1.jpg', 900, 1.35)}">
 <div><h3 class="h3t">Epson SureColor P9500</h3>
  <p class="tx">Wielkoformatowa drukarka fotograficzna do 44 cali (112 cm szerokości) z 12 tuszami pigmentowymi UltraChrome – z jasnymi odcieniami i dodatkowymi kolorami, które poszerzają gamut i wygładzają przejścia tonalne. Osobne czernie do papierów matowych i błyszczących dają głęboką czerń na każdym podłożu. Drukujemy z arkuszy i z roli: od A4 do A0 i dłuższych formatów panoramicznych.</p>
  <p class="tx">Druk sterujemy z RIP-u <b>Mirage</b> – z profilem ICC przygotowanym dla każdego papieru, kontrolą ilości tuszu i powtarzalnymi ustawieniami. Dzięki temu dodruk tej samej edycji po miesiącu wygląda tak samo jak pierwszy egzemplarz.</p></div>
</div>
<div class="gear">
 <img src="{thumb('img/hf/wydruk-probny-1.jpg', 900, 1.35)}">
 <div><h3 class="h3t">EIZO ColorEdge CG319X</h3>
  <p class="tx">31-calowy monitor 4K (4096×2160) klasy referencyjnej, z pokryciem 99% Adobe RGB i wbudowanym czujnikiem, który sam kalibruje ekran. Kolor na monitorze jest powtarzalny dzień po dniu, a z profilem wybranego papieru (soft proof) widać, jak praca wyjdzie na wydruku – zanim uruchomimy drukarkę.</p>
  <p class="tx">Chcesz zobaczyć swój plik na tym monitorze? Umów się na wizytę w pracowni – razem ocenimy kolor i dobierzemy papier.</p></div>
</div>
<div class="facts">{''.join(f'<div><b>{a}</b><span>{b}</span></div>' for a, b in [('112 cm', 'maks. szerokość wydruku'), ('12', 'tuszów pigmentowych'), ('99%', 'Adobe RGB na monitorze'), ('A4–A0', 'formaty z cennika')])}</div>''', title='Sprzęt: Epson P9500, RIP Mirage, EIZO')

# ————— 5. proces i plik —————
steps = [('Konsultacja', 'Rozmawiamy o pracy, papierze, formacie i nakładzie. Możesz przyjść z oryginałem albo przysłać plik.'),
         ('Plik lub reprodukcja', 'Przyjmujemy pliki w pełnej rozdzielczości. Obrazy i grafiki możemy zreprodukować w pracowni.'),
         ('Soft proof', 'Plik oglądamy na EIZO z profilem ICC wybranego papieru – widać, jak zachowa się kolor i czerń.'),
         ('Wydruk próbny', 'Drukujemy próbkę (A4 albo fragment 1:1) na docelowym papierze. Poprawiamy, aż zaakceptujesz.'),
         ('Druk edycji', 'Drukujemy całość na P9500 i sprawdzamy każdy egzemplarz w świetle o stałej temperaturze barwowej.'),
         ('Wykończenie', 'Schnięcie, przycięcie, numeracja i pieczęć (Digigraphie®), pakowanie płasko lub w tubie.')]
page(f'''<p class="eyebrow">Jak pracujemy</p>
<h2 class="h2">Od pliku do <em>gotowej odbitki</em></h2>
<div class="steps6">{''.join(f'<div><span>0{i}</span><b>{t}</b><p>{d}</p></div>' for i, (t, d) in enumerate(steps, 1))}</div>
<div class="two mt">
 <div><h3 class="h3s">Jak przygotować plik</h3>
  <ul class="ticks sm">
   <li><b>Format:</b> TIFF lub PSD (spłaszczony), najlepiej 16 bitów; JPG w najwyższej jakości też przyjmiemy.</li>
   <li><b>Kolor:</b> RGB z osadzonym profilem – Adobe RGB (1998), ProPhoto RGB albo sRGB. Nie zamieniaj na CMYK.</li>
   <li><b>Rozdzielczość:</b> 300 ppi w docelowym rozmiarze (minimum ok. 240 ppi). Większe pliki nie szkodzą.</li>
   <li><b>Margines:</b> przy edycji z podpisem zostaw biały margines 2–5 cm – miejsce na numer i podpis.</li>
   <li><b>Wyostrzenie:</b> wyślij plik bez wyostrzania do druku – dopasujemy je do papieru i formatu.</li>
   <li><b>Większe pliki:</b> link (Dysk Google, WeTransfer) albo nośnik w pracowni.</li>
  </ul></div>
 <div><h3 class="h3s">Profile ICC i soft proof</h3>
  <p class="tx">Każdy papier ma inny zakres barw i inną czerń. Dlatego dla każdego papieru używamy osobnego profilu ICC wykonanego dla naszej drukarki. Na życzenie udostępniamy profil – możesz sam zrobić soft proof w Photoshopie albo Lightroomie i ocenić pracę przed zamówieniem.</p>
  <p class="tx">Kolor przeliczamy zwykle metodą percepcyjną albo kolorymetryczną względną z kompensacją punktu czerni – dobieramy ją do zdjęcia na wydruku próbnym.</p>
  <p class="callout">Nie wiesz, który papier wybrać? Zamów <b>wydruk próbny A4 za {price("wydruk-probny")}</b> – porównasz papier z monitorem i dostaniesz profil ICC.</p></div>
</div>
<h3 class="h3">Ile pikseli potrzeba?</h3>
<table class="cmp3"><tr><th>Format</th><th>Wymiar</th><th>Najlepiej (300 ppi)</th><th>Minimum (ok. 240 ppi)</th></tr>{''.join(f'<tr><td>{a}</td><td>{b[0]}×{b[1]} mm</td><td>{round(b[0]/25.4*300)}×{round(b[1]/25.4*300)} px</td><td>{round(b[0]/25.4*240)}×{round(b[1]/25.4*240)} px</td></tr>' for a, b in [('A4', (210, 297)), ('A3', (297, 420)), ('A2', (420, 594)), ('A1', (594, 841)), ('A0', (841, 1189))])}</table>
<p class="note">Duże formaty ogląda się z większej odległości – przy A1 i A0 często wystarcza 150–200 ppi. Sprawdzimy plik przed drukiem i powiemy, jak duży wydruk da się z niego zrobić.</p>''', title='Jak pracujemy i jak przygotować plik')

# ————— 6. jak wybrać papier —————
def avail(p):
    if p.get('stock'): return f'od ręki {"–".join(p["stock"])}, większe na zam.'
    return 'na zamówienie +2–4 dni' if p.get('order') else 'od ręki w pracowni'
GRP = {'mat': ('Matowe bawełniane', 'Spokojny kolor, brak odblasków, bardzo płynne przejścia. Uniwersalne – fotografia, krajobraz, reprodukcje, wydruk za szkłem.', '#0f8f9e'),
       'faktura': ('Z fakturą – artystyczne', 'Wyczuwalna struktura papieru akwarelowego lub graficznego. Wydruk wygląda jak praca na papierze – grafika, rysunek, akwarela.', '#c8146e'),
       'baryt': ('Barytowe – jak odbitka z ciemni', 'Lekki połysk lub satyna, najgłębsza czerń i największa tonalność. Fotografia czarno-biała, portret, edycje kolekcjonerskie.', '#b8860b')}
order = [p for p in PAPERS if not p.get('order')] + [p for p in PAPERS if p.get('order') and p.get('stock')] + [p for p in PAPERS if p.get('order') and not p.get('stock')]
order = sorted(order, key=lambda p: (bool(p.get('order')) and not p.get('stock'), p['slug'] == 'fine-art-imprime'))
rows = ''.join(f'<tr><td>{E(p["name"])}</td><td><i class="dot" style="background:{GRP[p["group"]][2]}"></i>{E(GRP[p["group"]][0].split(" –")[0])}</td><td>{p["g"]} g</td><td>{E(p["base"])}</td><td>{E(p["white"])}</td><td>{"tak" if p.get("digi") else "–"}</td><td>{E(avail(p))}</td><td><b>{zl(tiers(p["slug"])[0][1])}</b></td></tr>' for p in order)
page(f'''<p class="eyebrow">Papiery</p>
<h2 class="h2">Jak wybrać <em>papier</em>?</h2>
<p class="lead sm">Papier zmienia odbiór pracy bardziej niż cokolwiek innego. Najpierw wybierz charakter powierzchni, potem odcień bieli. Wszystkie papiery bawełniane z listy nadają się do edycji Digigraphie®.</p>
<div class="grp">{''.join(f'<div style="--c:{c}"><b>{t}</b><p>{d}</p></div>' for t, d, c in GRP.values())}</div>
<table class="mt cmp"><tr><th>Papier</th><th>Rodzaj</th><th>Gramatura</th><th>Baza</th><th>Biel</th><th>Digigraphie®</th><th>Dostępność</th><th>A4 od</th></tr>{rows}</table>
<div class="two mt">
 <div><h3 class="h3s">Biel naturalna czy jasna?</h3><p class="tx">Papiery w jasnej bieli mają czystszy, chłodniejszy ton i mocniejszy kontrast – dobre do koloru i architektury. Naturalna (ciepła) biel bez rozjaśniaczy optycznych jest najbardziej stabilna w czasie i daje klasyczny, „muzealny” wygląd.</p></div>
 <div><h3 class="h3s">Mat czy połysk?</h3><p class="tx">Mat nie odbija światła i dobrze wygląda za szkłem w każdym oświetleniu. Baryt i satyna mają głębszą czerń i więcej szczegółu w cieniach, ale lekko odbijają światło – najlepiej wyglądają z bliska, przy rozproszonym świetle.</p></div>
</div>''', title='Jak wybrać papier – porównanie')

# ————— 7–11. papiery po 2 na stronę —————
def pcard(p):
    tt = tiers(p['slug']); st = p.get('stock') or []
    cells = ''.join(f'<div class="{"st" if (not p.get("order") or k in st) else ""}"><span>{k}</span><b>{zl(v)}</b></div>' for k, v in tt)
    badge = f'<span class="bd {"ok" if not p.get("order") else ("half" if st else "ord")}">{E(avail(p))}</span>' + ('<span class="bd dg">Digigraphie®</span>' if p.get('digi') else '') + (f'<span class="bd" style="background:{GRP[p["group"]][2]}">{E(GRP[p["group"]][0].split(" –")[0])}</span>')
    return f'''<div class="pp">
 <img src="{thumb(BYS[p["slug"]]["img"], 900, 0.78)}">
 <div class="ppt">
  <div class="bds">{badge}</div>
  <h3 class="h3t">{E(p["name"])}</h3>
  <p class="pl">{E(p["lead"])}</p>
  <p class="tx">{E(p["desc"])}</p>
  <table class="kv sm"><tr><td>Baza</td><td>{E(p["base"])}, {p["g"]} g/m²</td></tr><tr><td>Powierzchnia</td><td>{E(p["surface"])}</td></tr><tr><td>Biel</td><td>{E(p["white"])}</td></tr><tr><td>Najlepszy do</td><td>{E(p["best"])}</td></tr></table>
  <div class="prices">{cells}</div>
  <p class="pu">aiprints.pl/{p["slug"]}</p>
 </div></div>'''
first = len(pages) + 1
for i in range(0, len(order), 2):
    pair = order[i:i + 2]
    head = '<p class="eyebrow">Papiery – opisy i ceny</p>' if i == 0 else '<p class="eyebrow">Papiery (cd.)</p>'
    page(head + ''.join(pcard(p) for p in pair))
toc.append(('Papiery – opisy i ceny A4–A0', first))

# ————— 12. Digigraphie – czym jest —————
page(f'''<p class="eyebrow">Digigraphie® by Epson</p>
<h2 class="h2">Znak jakości dla <em>limitowanych edycji</em></h2>
<div class="two">
 <div>
  <p class="lead">Digigraphie® to standard stworzony przez Epson dla świata sztuki: pozwala artyście wydać pracę w niewielkim, z góry określonym nakładzie, a kolekcjonerowi daje pewność, że kupuje oryginalny, kontrolowany egzemplarz – a nie kolejną kopię.</p>
  <h3 class="h3s">Jak powstał</h3>
  <p class="tx">Znak ogłoszono 13 listopada 2003 roku w Paryżu, podczas obchodów stulecia Salonu Jesiennego. Wcześniej fotografowie, malarze, rzeźbiarze i pracownie litograficzne od lat drukowali na sprzęcie Epson, ale każdy nazywał swoje wydruki inaczej – brakowało wspólnego, sprawdzalnego standardu. Epson France zarejestrował nazwę Digigraphie® we francuskim urzędzie patentowym INPI i jako znak wspólnotowy, więc obowiązuje w całej Europie.</p>
  <h3 class="h3s">Kto pilnuje zasad</h3>
  <p class="tx">Kryteria ustalił komitet złożony z fotografów, malarzy i rzeźbiarzy. Znak mogą stosować tylko pracownie i artyści, którzy spełniają warunki programu: certyfikowana drukarka Epson, oryginalne tusze pigmentowe UltraChrome i papier z listy zatwierdzonej przez Epson po testach w niezależnych laboratoriach.</p>
 </div>
 <div>
  <img src="{thumb('img/hf/fine-art-druk-1.jpg', 800, 0.9)}" class="ph">
  <div class="req">{''.join(f'<div><span>{n}</span><p><b>{a}</b> {b}</p></div>' for n, a, b in [
   ('1', 'Drukarka', '– certyfikowana drukarka Epson z tuszami pigmentowymi (u nas SureColor P9500).'),
   ('2', 'Tusze', '– oryginalne pigmentowe Epson UltraChrome.'),
   ('3', 'Papier', '– wyłącznie z listy papierów zatwierdzonych do Digigraphie®.'),
   ('4', 'Edycja', '– limitowany nakład, każdy egzemplarz numerowany i podpisany.'),
   ('5', 'Oznaczenie', '– tłoczona pieczęć i certyfikat autentyczności.')])}</div>
 </div>
</div>
<h3 class="h3">Wydruk fine art a edycja Digigraphie®</h3>
<table class="cmp3"><tr><th></th><th>Wydruk fine art</th><th>Edycja Digigraphie®</th></tr>{''.join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in [
 ('Drukarka i tusze', 'Epson P9500, tusze pigmentowe UltraChrome', 'to samo – wymóg programu'),
 ('Papier', 'dowolny z naszej listy', 'tylko papier zatwierdzony do Digigraphie®'),
 ('Nakład', 'dowolny, dodruk w każdej chwili', 'limitowany, ustalony przed drukiem'),
 ('Oznaczenie', 'opcjonalny podpis artysty', 'numer, podpis, tłoczona pieczęć'),
 ('Dokument', '–', 'certyfikat autentyczności dla każdego egzemplarza'),
 ('Dla kogo', 'wystawa, portfolio, dekoracja, prezent', 'sprzedaż prac, galerie, kolekcjonerzy')])}</table>''', title='Digigraphie® – czym jest')

# ————— 13. Digigraphie – edycja, dla kogo —————
page(f'''<p class="eyebrow">Digigraphie® w praktyce</p>
<h2 class="h2">Jak wygląda <em>edycja</em></h2>
<div class="two">
 <div>
  <ul class="ticks">
   <li><b>Nakład ustalasz z góry</b> – np. 10, 30 albo 50 egzemplarzy w danym formacie. Po zamknięciu edycji nie drukujemy jej ponownie.</li>
   <li><b>Numer i podpis</b> – każdy egzemplarz dostaje numer (np. 7/30) i podpis artysty, zwykle ołówkiem na marginesie.</li>
   <li><b>Tłoczona pieczęć</b> – sucha pieczęć Digigraphie® naszej pracowni, wyczuwalna pod palcami, nie do podrobienia skanerem.</li>
   <li><b>Certyfikat autentyczności</b> – tytuł, autor, numer egzemplarza i nakład, format, papier, data druku, podpisy artysty i pracowni.</li>
   <li><b>Druk na żądanie</b> – nie musisz drukować całej edycji naraz. Drukujemy kolejne egzemplarze, gdy są potrzebne, z tym samym profilem i ustawieniami.</li>
  </ul>
  <p class="callout">Edycja Digigraphie® w AiPrints.pl – <b>{price("digigraphie-edycja")}</b> za egzemplarz (zależnie od papieru i formatu). Wycenę całej edycji przygotujemy po konsultacji.</p>
 </div>
 <img src="{thumb('img/hf/wydruk-w-ramie-1.jpg', 800, 0.75)}" class="ph">
</div>
<h3 class="h3">Dla kogo</h3>
<div class="who">{''.join(f'<div><b>{t}</b><p>{d}</p></div>' for t, d in [
 ('Artyści i fotografowie', 'Większy zasięg prac bez utraty kontroli: nakład, jakość i liczba egzemplarzy są w Twoich rękach. Każda odbitka jest numerowana i podpisana.'),
 ('Galerie', 'Limitowane serie numerowanych i podpisanych prac poszerzają ofertę – obok oryginałów można sprzedawać certyfikowane edycje.'),
 ('Spadkobiercy i fundacje', 'Digigraphie® Collection pozwala wydać prace zmarłego artysty w kontrolowanym nakładzie i przypomnieć jego twórczość.'),
 ('Muzea', 'Edycje dla zwiedzających – np. Luwr przy wystawie Ingres’a wydał 12 limitowanych reprodukcji w standardzie Digigraphie® Collection.')])}</div>
<p class="note">Informacje o historii i zasadach programu na podstawie materiałów Epson („Digigraphie®”, wersja polska). Digigraphie® i UltraChrome są znakami towarowymi Seiko Epson Corporation. Lista zatwierdzonych papierów: digigraphie.com.</p>''', title='Digigraphie® – edycja krok po kroku')

# ————— 14. usługi i ceny —————
SV = [('wydruk-probny', 'Wydruk próbny i dopasowanie barw', 'Próbka A4 na wybranym papierze, porównanie z monitorem, profil ICC.'),
      ('digigraphie-edycja', 'Edycja limitowana Digigraphie®', 'Numeracja, podpis, tłoczona pieczęć i certyfikat dla każdego egzemplarza.'),
      ('reprodukcja-obrazu', 'Reprodukcja obrazu lub grafiki', 'Zdjęcie lub skan pracy, korekta barw do oryginału, wydruk na papierze lub płótnie.'),
      ('fine-art-druk', 'Wydruk wielkoformatowy fine art', 'Do 112 cm szerokości – formaty niestandardowe i panoramy.'),
      ('wydruk-w-ramie', 'Wydruk w ramie z passe-partout', 'Rama drewniana czarna, biała lub dąb, passe-partout bezkwasowe, szkło antyrefleks.'),
      ('wydruk-wystawowy', 'Wydruk wystawowy', 'Fotografia na piance 5 mm lub Dibond 3 mm, laminat mat, zawieszka.'),
      ('portfolio-box', 'Portfolio box', 'Lniane pudełko z grawerem i 20 odbitek 15×21 na papierze fine art.')]
def svrow(s, t, d):
    tt = tiers(s); pr = ' · '.join(f'{k} <b>{zl(v)}</b>' for k, v in tt) if tt else f'<b>{price(s)}</b>'
    return f'<div class="sv"><img src="{thumb(BYS[s]["img"], 420, 1.25)}"><div><h4>{E(t)}</h4><p>{E(d)}</p><p class="svp">{pr}</p></div></div>'
page(f'''<p class="eyebrow">Usługi</p>
<h2 class="h2">Usługi i <em>ceny</em></h2>
<div class="svg">{''.join(svrow(*x) for x in SV)}
<div class="sv txt"><div><h4>Papiery – cennik A4–A0</h4><p>Od ręki: Photo Rag Baryta od {zl(tiers("fine-art-bawelna")[0][1])}, ImPrime od {zl(tiers("fine-art-imprime")[0][1])}, German Etching A4–A3. Na zamówienie (+2–4 dni): A4 35 zł, A3 59 zł.</p><p class="svp">Strony 7–11</p></div></div></div>
<p class="note">Ceny regularne brutto (z VAT 23%) według stanu na {DATA}. Obowiązują ceny w sklepie w chwili zamówienia. Dla artystów, galerii i firm wystawiamy faktury VAT.</p>''', title='Usługi i ceny')

# ————— 15. pielęgnacja + zamówienie —————
import segno
for nm, url in (('qr1', 'https://aiprints.pl/dla-fotografow?utm_source=katalog-fineart&utm_medium=druk'), ('qr2', 'https://aiprints.pl/druk-dla-artystow?utm_source=katalog-fineart&utm_medium=druk')):
    segno.make(url, error='m').save(f'{W}/{nm}.svg', scale=6, dark='#141210', light=None, border=0)
page(f'''<p class="eyebrow">Pielęgnacja i zamówienie</p>
<h2 class="h2">Jak dbać o <em>wydruk</em></h2>
<div class="care">{''.join(f'<div><b>{t}</b><p>{d}</p></div>' for t, d in [
 ('Dotykaj w rękawiczkach', 'Bawełniane lub nitrylowe rękawiczki – tłuszcz z palców zostawia ślady, zwłaszcza na barycie i satynie.'),
 ('Daj mu wyschnąć', 'Przed oprawą za szkłem albo zamknięciem w teczce odczekaj ok. 24 godzin – tusz pigmentowy musi się ustabilizować.'),
 ('Oprawiaj bezkwasowo', 'Passe-partout i podkład bezkwasowe, szkło antyrefleks lub z filtrem UV. Wydruk nie powinien dotykać szyby.'),
 ('Unikaj słońca', 'Nie wieszaj w pełnym słońcu ani nad kaloryferem. Najlepiej rozproszone światło, stała temperatura i umiarkowana wilgotność.'),
 ('Przechowuj płasko', 'W teczce lub pudełku bezkwasowym, przełożone bibułą. Nie w koszulkach z PCV i nie zwinięte na stałe.'),
 ('Nie laminuj', 'Laminat i klej zmieniają charakter papieru muzealnego i obniżają wartość edycji – lepsza oprawa za szkłem.')])}</div>
<div class="two mt">
 <div><h3 class="h3s">Jak zamówić</h3>
  <ul class="ticks sm">
   <li><b>Online:</b> wybierz papier i format w sklepie, wgraj plik i zapłać – BLIK, karta, Apple Pay, Google Pay.</li>
   <li><b>Edycja, reprodukcja, nietypowy format:</b> napisz albo zadzwoń – wycenę przygotujemy w 24 h w dni robocze.</li>
   <li><b>W pracowni:</b> obejrzysz papiery i plik na monitorze EIZO – najlepiej po wcześniejszym umówieniu.</li>
   <li><b>Dostawa:</b> Paczkomat 5 zł, kurier 19,99 zł, odbiór w Chorzowie 0 zł, od 149 zł gratis. Duże formaty wysyłamy w tubie.</li>
  </ul>
  <p class="tx"><b>AiPrints.pl – Artur Dombrowski</b> · ul. Okrężna 98B, 41-500 Chorzów<br>tel. <b>609 040 274</b> · kontakt@aiprints.pl · aiprints.pl</p></div>
 <div class="qrs"><div><img src="{W}/qr1.svg"><span>Cennik papierów i zamówienie<br><b>aiprints.pl/dla-fotografow</b></span></div><div><img src="{W}/qr2.svg"><span>Fine art i Digigraphie®<br><b>aiprints.pl/druk-dla-artystow</b></span></div></div>
</div>
<h3 class="h3">Jak pakujemy</h3>
<div class="care">{''.join(f'<div><b>{t}</b><p>{d}</p></div>' for t, d in [
 ('Płasko do A3', 'W kopercie lub kartonie z usztywnieniem, przełożone bibułą – bez zginania.'),
 ('W tubie od A2', 'Zwinięte zadrukiem na zewnątrz, w tubie Ø70 mm – mieści się w Paczkomacie. Po rozpakowaniu rozprostuj pod lekkim obciążeniem.'),
 ('Edycje i oprawa', 'Prace w ramie i edycje kolekcjonerskie wysyłamy kurierem w kartonie z narożnikami albo do odbioru w pracowni.')])}</div>
<p class="note">Katalog ma charakter informacyjny i nie stanowi oferty w rozumieniu Kodeksu cywilnego. Zdjęcia papierów i wydruków są poglądowe (wizualizacje) – próbki papierów pokażemy w pracowni.</p>''', title='Pielęgnacja, zamówienie, kontakt')

# ————— 16. tylna okładka —————
page(f'''<div class="cov back">
 <img class="cov-ph" src="{thumb('img/hf/wydruk-wystawowy-1.jpg', 1400, 216 / 150)}" style="height:150mm">
 <div class="cov-txt">
  <img src="{B}/public/img/logo-white.svg" class="cov-logo">
  <h2 class="cov-h sm">Masz pracę, która zasługuje<br><em>na więcej niż ekran?</em></h2>
  <p class="cov-lead">Przyjdź z plikiem albo oryginałem – pokażemy papiery, ocenimy kolor na monitorze EIZO i wydrukujemy próbkę.</p>
  <p class="bk"><b>609 040 274</b> · kontakt@aiprints.pl<br>ul. Okrężna 98B, 41-500 Chorzów · <b>aiprints.pl</b></p>
  <p class="tags">#drukpigmentowy #fineart #giclee #digigraphie #hahnemuhle</p>
 </div></div>''', 'dark nonum')
assert len(pages) % 4 == 0, len(pages)
TOCH = ''.join(f'<div><span>{E(n)}</span><b>{pg}</b></div>' for n, pg in toc)
pages[1] = (pages[1][0].replace('@@TOC@@', TOCH), pages[1][1])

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
.sheet{width:213mm;height:303mm;position:relative;overflow:hidden;page-break-after:always;background:#f7f5f1}
.sheet.dark{background:#141210;color:#fff}
.trim{position:absolute;top:3mm;width:210mm;height:297mm}
.sheet.r .trim{left:0}.sheet.l .trim{left:3mm}
.page{position:absolute;inset:0;padding:15mm 14mm 18mm}
.sheet.r .page{padding-left:17mm}.sheet.l .page{padding-right:17mm}
.pn{position:absolute;bottom:9mm;left:17mm;right:17mm;display:flex;justify-content:space-between;font-size:7pt;color:#8a857d}
.sheet.l .pn{flex-direction:row-reverse}
em{font-style:normal;color:#b0125f}
.eyebrow{font-size:7pt;letter-spacing:.2em;text-transform:uppercase;color:#b0125f;font-weight:600}
.eyebrow.light{color:#ff7ab8;margin-top:6mm}
.h2{font-family:"Instrument Serif",serif;font-weight:400;font-size:34pt;line-height:.98;margin:2mm 0 5mm}
.h3{font-family:"Instrument Serif",serif;font-weight:400;font-size:19pt;margin:6mm 0 3mm}
.h3s{font-size:10pt;font-weight:700;margin:4mm 0 1.6mm}
.h3t{font-family:"Instrument Serif",serif;font-weight:400;font-size:19pt;line-height:1.02;margin:1mm 0 2mm}
.lead{font-size:10.8pt;line-height:1.5;color:#4d4943}.lead.sm{font-size:9.4pt;line-height:1.45;margin:-1mm 0 4mm}
.tx{font-size:9.3pt;line-height:1.52;color:#3a3732;margin-bottom:2mm}.tx i{font-style:italic}
.note{font-size:7.4pt;line-height:1.45;color:#8a857d;margin-top:5mm}
.two{display:grid;grid-template-columns:1.12fr 1fr;gap:8mm;align-items:start}.two.mt,.mt{margin-top:5mm}
.ph{width:100%;border-radius:3mm;display:block}
.ticks{list-style:none;margin-top:4mm;display:grid;gap:2.2mm;font-size:9.6pt;line-height:1.48;color:#3a3732}.ticks.sm{font-size:8.7pt;gap:1.9mm;margin-top:2mm}
.ticks li{padding-left:5mm;position:relative}.ticks li:before{content:"";position:absolute;left:0;top:1.5mm;width:2mm;height:2mm;border-radius:50%;background:#b0125f}
.toc{display:grid;grid-template-columns:1fr 1fr;gap:0 8mm;font-size:9pt}
.toc div{display:flex;justify-content:space-between;border-bottom:.2mm solid #ddd7ce;padding:2mm 0}.toc b{color:#b0125f}
.kv{width:100%;border-collapse:collapse;font-size:8.6pt}.kv td{padding:1.6mm 2mm 1.6mm 0;border-bottom:.2mm solid #ddd7ce;vertical-align:top;line-height:1.35;color:#3a3732}.kv td:first-child{font-weight:600;color:#141210;width:30%}
.kv.sm{font-size:8pt;margin-top:2mm}.kv.sm td{padding:1.3mm 2mm 1.3mm 0}
.gear{display:grid;grid-template-columns:72mm 1fr;gap:7mm;margin-bottom:6mm;align-items:start}.gear img{width:100%;border-radius:3mm;display:block}
.facts{display:grid;grid-template-columns:repeat(4,1fr);gap:3mm}.facts div{background:#141210;color:#fff;border-radius:3mm;padding:4mm}
.facts b{display:block;font-family:"Instrument Serif",serif;font-weight:400;font-size:28pt;line-height:1;color:#ff7ab8}.facts span{font-size:8.4pt;color:#c9c4bb}
.steps6{display:grid;grid-template-columns:repeat(3,1fr);gap:3mm}.steps6 div{background:#fff;border:.2mm solid #e5e1da;border-radius:3mm;padding:3.6mm}
.steps6 span{font-family:"Instrument Serif",serif;font-size:21pt;color:#b0125f;line-height:1}.steps6 b{display:block;font-size:10pt;margin-top:1mm}.steps6 p{font-size:8.3pt;line-height:1.42;color:#6b665e;margin-top:.8mm}
.callout{margin-top:4mm;background:#141210;color:#e9e5de;border-radius:3mm;padding:4mm 4.5mm;font-size:9pt;line-height:1.45}.callout b{color:#ff7ab8}
.grp{display:grid;grid-template-columns:repeat(3,1fr);gap:3mm}.grp div{border-left:1.5mm solid var(--c);background:#fff;padding:3mm 3.5mm;border-radius:0 2.5mm 2.5mm 0}
.grp b{font-size:9.6pt}.grp p{font-size:8.2pt;line-height:1.4;color:#55514b;margin-top:1mm}
table.cmp{width:100%;border-collapse:collapse;font-size:7.6pt}
table.cmp th{text-align:left;font-size:5.9pt;letter-spacing:.1em;text-transform:uppercase;color:#8a857d;padding:1.6mm 1.5mm 1.6mm 0;border-bottom:.3mm solid #141210}
table.cmp td{padding:2.3mm 1.5mm 1.9mm 0;border-bottom:.2mm solid #ddd7ce;vertical-align:top;line-height:1.3}table.cmp td:first-child{font-weight:600;width:24%}
.dot{display:inline-block;width:2mm;height:2mm;border-radius:50%;margin-right:1mm;vertical-align:middle}
.pp{display:grid;grid-template-columns:74mm 1fr;gap:6mm;height:126mm;margin-top:3mm;padding-bottom:3mm;border-bottom:.2mm solid #ddd7ce;overflow:hidden}
.pp:last-child{border-bottom:0}
.pp>img{width:74mm;height:118mm;object-fit:cover;border-radius:3mm;display:block}
.ppt{overflow:hidden}
.bds{display:flex;flex-wrap:wrap;gap:1.2mm}.bd{font-size:6.6pt;font-weight:700;color:#fff;background:#6b665e;padding:.7mm 2mm;border-radius:5mm;letter-spacing:.02em}
.bd.ok{background:#1f7a3a}.bd.half{background:#0f8f9e}.bd.ord{background:#8a6d1f}.bd.dg{background:#141210}
.pl{font-size:9.8pt;font-weight:600;line-height:1.35;margin-bottom:1.4mm}
.prices{display:grid;grid-template-columns:repeat(5,1fr);gap:1.2mm;margin-top:2.4mm}.prices div{background:#fff;border:.2mm solid #e0dbd2;border-radius:2mm;padding:1.4mm 0;text-align:center}
.prices div.st{border-color:#1f7a3a}.prices span{display:block;font-size:7pt;color:#8a857d}.prices b{font-size:10pt}
.pu{font-size:7.4pt;color:#b0125f;margin-top:1.6mm}
.req{display:grid;gap:1.8mm;margin-top:4mm}.req div{display:grid;grid-template-columns:7mm 1fr;gap:2mm;align-items:start}.req span{width:6mm;height:6mm;border-radius:50%;background:#b0125f;color:#fff;font-size:7.5pt;font-weight:700;display:flex;align-items:center;justify-content:center}
.req p{font-size:8.8pt;line-height:1.4;color:#3a3732}
.who{display:grid;grid-template-columns:repeat(2,1fr);gap:3mm}.who div{background:#fff;border:.2mm solid #e5e1da;border-radius:3mm;padding:3.5mm}.who b{font-size:10pt}.who p{font-size:8.5pt;line-height:1.42;color:#55514b;margin-top:1mm}
.svg{display:grid;grid-template-columns:1fr 1fr;gap:3.5mm}
.sv{display:grid;grid-template-columns:34mm 1fr;gap:3.5mm;background:#fff;border:.2mm solid #e5e1da;border-radius:3mm;padding:3mm;align-items:start;height:52mm;overflow:hidden}
.sv img{width:34mm;height:28mm;object-fit:cover;border-radius:2mm;display:block}.sv.txt{grid-template-columns:1fr;background:#141210;color:#fff;border:0}.sv.txt p{color:#c9c4bb}
.sv h4{font-size:10pt;line-height:1.2}.sv p{font-size:8.2pt;line-height:1.4;color:#55514b;margin-top:1mm}.sv .svp{font-size:8.6pt;color:#141210;margin-top:1.6mm}.sv.txt .svp{color:#ff7ab8}
.care{display:grid;grid-template-columns:repeat(3,1fr);gap:3mm}.care div{background:#fff;border:.2mm solid #e5e1da;border-radius:3mm;padding:3.5mm}.care b{font-size:9.8pt}.care p{font-size:8.4pt;line-height:1.42;color:#55514b;margin-top:1mm}
.qrs{display:grid;grid-template-columns:1fr 1fr;gap:5mm;margin-top:6mm}.qrs div{text-align:center}.qrs img{width:32mm;height:32mm}.qrs span{display:block;font-size:8.4pt;margin-top:2mm;color:#55514b}
.cov{position:absolute;inset:-3mm;display:flex;flex-direction:column}
.cov-ph{width:100%;height:170mm;object-fit:cover;display:block}
.cov-txt{padding:8mm 17mm 0 20mm;flex:1;display:flex;flex-direction:column}
.cov-logo{height:10mm;width:auto;align-self:flex-start}
.cov-h{font-family:"Instrument Serif",serif;font-weight:400;font-size:44pt;line-height:.95;margin-top:3mm}.cov-h em{color:#ff7ab8}.cov-h.sm{font-size:32pt;margin-top:6mm}
.cov-lead{font-size:9.4pt;line-height:1.55;color:#c9c4bb;margin-top:4mm;max-width:165mm}
.cov-foot{margin-top:auto;margin-bottom:19mm;font-size:7.8pt;color:#c9c4bb}.cov-foot b{color:#fff}
.back .cov-txt{padding:8mm 20mm 0 17mm}
.bk{margin-top:8mm;font-size:11.5pt;line-height:1.6;color:#c9c4bb}.bk b{color:#fff}
table.cmp3{width:100%;border-collapse:collapse;font-size:8.4pt}
table.cmp3 th{text-align:left;font-size:6.6pt;letter-spacing:.1em;text-transform:uppercase;color:#8a857d;padding:1.8mm 2mm 1.8mm 0;border-bottom:.3mm solid #141210}
table.cmp3 td{padding:2.2mm 3mm 2.2mm 0;border-bottom:.2mm solid #ddd7ce;vertical-align:top;line-height:1.35;color:#3a3732}table.cmp3 td:first-child{font-weight:600;color:#141210;width:22%}
.tags{margin-top:auto;margin-bottom:19mm;font-size:7.6pt;color:#8a857d}
'''
out = []
for i, (body, cls) in enumerate(pages, 1):
    side = 'r' if i % 2 else 'l'
    foot = '' if 'nonum' in cls else f'<div class="pn"><span>AiPrints.pl · Fine art i Digigraphie® {TODAY.year}/{TODAY.year + 1}</span><span>{i}</span></div>'
    out.append(f'<section class="sheet {side} {cls}"><div class="trim"><div class="page">{body}</div>{foot}</div></section>')
HT = W + '/katalog.html'
open(HT, 'w', encoding='utf-8').write(f'<!doctype html><html lang="pl"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(out)}</body></html>')
print('stron', len(pages), 'html', HT)

JS = r'''
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://'+process.argv[2],{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
const over=await p.evaluate(()=>[...document.querySelectorAll('.page')].map((s,i)=>{const r=s.getBoundingClientRect();return [...s.querySelectorAll('*')].some(e=>{const q=e.getBoundingClientRect();return q.height>0&&q.bottom>r.bottom-15*3.78+0.5&&!e.closest('.cov')})?i+1:0}).filter(Boolean));
if(over.length)console.log('UWAGA – treść w dolnym marginesie / poza stroną:',over.join(', '));
const clip=await p.evaluate(()=>[...document.querySelectorAll('.pp,.ppt,.sv')].filter(e=>e.scrollHeight>e.clientHeight+1).map(e=>(e.querySelector('h3,h4')||{}).textContent));
if(clip.length)console.log('UWAGA – ucięty tekst:',clip.join(' | '));
await p.pdf({path:process.argv[3],printBackground:true,preferCSSPageSize:true});await b.close();})();
'''
open(W + '/r.cjs', 'w').write(JS)
RAW = W + '/raw.pdf'
subprocess.run(['node', W + '/r.cjs', HT, RAW], check=True, cwd=B)

# ————————————————— PDF-y —————————————————
from pypdf import PdfReader, PdfWriter, Transformation
from pypdf.generic import RectangleObject
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
r = PdfReader(RAW); n = len(r.pages)
TW, TH, BL = 210 * mm, 297 * mm, 3 * mm
def trim_of(i): return (0 if i % 2 == 0 else BL, BL)
w1 = PdfWriter()
for i, pg in enumerate(r.pages):
    x, y = trim_of(i); w1.add_page(pg); q = w1.pages[-1]
    q.trimbox = RectangleObject([x, y, x + TW, y + TH]); q.bleedbox = q.mediabox
F1 = OUTD + f'/{PFX}-strony-ze-spadem.pdf'

def blank(w, h, text=None):
    buf = io.BytesIO(); c = canvas.Canvas(buf, pagesize=(w, h))
    if text: text(c)
    c.showPage(); c.save(); buf.seek(0); return PdfReader(buf).pages[0]

# finisher: Xerox C75 nie drukuje do krawędzi → strona zmniejszona do pola 196×283 mm (białe 7 mm wokół), wyśrodkowana na A4
MG = 7 * mm; S = min((TW - 2 * MG) / TW, (TH - 2 * MG) / TH)
def placed(i, x0, y0):
    """strona i (bez spadu) zmniejszona i wstawiona na arkusz w (x0, y0) = lewy dolny róg pola A4"""
    x, y = trim_of(i)
    return Transformation().translate(-x, -y).scale(S, S).translate(x0 + (TW - TW * S) / 2, y0 + (TH - TH * S) / 2)
def clipped(i):
    pg = PdfReader(RAW).pages[i]; x, y = trim_of(i)
    pg.mediabox = RectangleObject([x, y, x + TW, y + TH]); pg.cropbox = pg.mediabox; return pg
w4 = PdfWriter()
for i in range(n):
    base = blank(TW, TH); base.merge_transformed_page(clipped(i), placed(i, 0, 0)); w4.add_page(base)
F4 = OUTD + f'/{PFX}-A4-do-finishera.pdf'
# A3 złożone: arkusz s – przód [n-1-2s | 2s], tył [2s+1 | n-2-2s]
A3W, A3H = 420 * mm, 297 * mm
w5 = PdfWriter()
for s in range(n // 4):
    for L, R in ((n - 1 - 2 * s, 2 * s), (2 * s + 1, n - 2 - 2 * s)):
        base = blank(A3W, A3H)
        base.merge_transformed_page(clipped(L), placed(L, 0, 0)); base.merge_transformed_page(clipped(R), placed(R, TW, 0))
        w5.add_page(base)
F5 = OUTD + f'/{PFX}-A3-broszura-finisher.pdf'

# SRA3 ze spadem i znacznikami (ręczne cięcie, składanie, zszywanie)
SW, SH = 450 * mm, 320 * mm
ox, oy = (SW - 2 * TW) / 2, (SH - TH) / 2
w3 = PdfWriter()
for s in range(n // 4):
    for L, R, side in ((n - 1 - 2 * s, 2 * s, 'przod'), (2 * s + 1, n - 2 - 2 * s, 'tyl')):
        def marks(c):
            c.setStrokeColorRGB(0, 0, 0); c.setLineWidth(0.25); g, ln = 3 * mm, 6 * mm
            for x in (ox, ox + 2 * TW):
                for y in (oy, oy + TH):
                    sx = -1 if x == ox else 1; sy = -1 if y == oy else 1
                    c.line(x + sx * g, y, x + sx * (g + ln), y); c.line(x, y + sy * g, x, y + sy * (g + ln))
            c.setDash(2, 2); c.line(ox + TW, oy - g, ox + TW, oy - g - ln); c.line(ox + TW, oy + TH + g, ox + TW, oy + TH + g + ln); c.setDash()
            c.setFont('Helvetica', 6.5); c.setFillColorRGB(.3, .3, .3)
            c.drawString(ox, oy - 3 * mm - 6 * mm - 2.5 * mm, f'Katalog fine art AiPrints - arkusz {s + 1}/{n // 4} {side} - str. {L + 1} | {R + 1} - ciac na A3 420x297, zlozyc na linii przerywanej, zszyc')
        base = blank(SW, SH, marks)
        for pi, x0 in ((L, ox - BL), (R, ox + TW)):
            base.merge_transformed_page(r.pages[pi], Transformation().translate(x0, oy - BL))
        w3.add_page(base)
F3 = OUTD + f'/{PFX}-broszura-SRA3.pdf'
for wr, f in ((w1, F1), (w3, F3), (w4, F4), (w5, F5)):
    wr.compress_identical_objects(remove_duplicates=True, remove_unreferenced=True); wr.write(f)
    print(f, round(os.path.getsize(f) / 1e6, 1), 'MB')

# podgląd: rozkładówki (z wersji do finishera)
with tempfile.TemporaryDirectory() as t:
    subprocess.run(['pdftoppm', '-r', '36', '-jpeg', F4, t + '/p'], check=True)
    ims = [Image.open(f'{t}/{f}').convert('RGB') for f in sorted(os.listdir(t))]
    pw, ph = ims[0].size
    spreads = [[None, ims[0]]] + [ims[i:i + 2] for i in range(1, n - 1, 2)] + [[ims[-1], None]]
    cols = 3; rows = -(-len(spreads) // cols); gap = 14
    sheet = Image.new('RGB', (cols * (2 * pw + gap) + gap, rows * (ph + gap) + gap), (210, 206, 200))
    for k, sp in enumerate(spreads):
        x = gap + (k % cols) * (2 * pw + gap); y = gap + (k // cols) * (ph + gap)
        for j, im in enumerate(sp):
            if im: sheet.paste(im, (x + j * pw, y))
    sheet.save(OUTD + f'/podglad-{PFX}-calosc.jpg', quality=85)
print('podgląd', OUTD + f'/podglad-{PFX}-calosc.jpg')
