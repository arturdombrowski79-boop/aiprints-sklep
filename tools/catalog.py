import csv, json, re, os
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows=list(csv.DictReader(open(B+'/data/baza-produktow.csv',encoding='utf-8-sig'),delimiter=';'))
CATS=[
 ('na-swieta','Na święta','Bombki z imieniem, kryształy z zimowym motywem i kalendarze 2027. Ozdoby z imieniem i zdjęciem na kolejny sezon.','#7a2e2a'),
 ('gotowe-prezenty','Gotowe prezenty – szybka wysyłka','Bez personalizacji i bez czekania na projekt: ozdoby świąteczne, figurki i gadżety z druku 3D i z drewna. Drukujemy i wycinamy od ręki – wysyłka w 1–3 dni robocze, Paczkomat 5 zł.','#5c4a7a'),
 ('prezenty-ze-zdjeciem','Prezenty ze zdjęciem','Wasze zdjęcie w szkle, na akrylu, płótnie i drewnie. Przed produkcją wysyłamy podgląd do akceptacji.','#2f4a6b'),
 ('odbitki-zdjec','Druk zdjęć i fine art','Odbitki z laboratoryjnej drukarki Epson SureLab D1000 (od 1,80 zł, zwykle w 24 h), powiększenia do 70×100 cm i druk pigmentowy fine art na papierach Hahnemühle i ImPrime z Epson P9500 – kolor ustawiany na skalibrowanym EIZO, certyfikat Digigraphie® za dopłatą.','#5a4636'),
 ('sesje-i-zdjecia','Fotografia, sesje i filmy','Zdjęcia do dokumentów, sesje portretowe, rodzinne i plenerowe, fotografia produktowa, architektury i z drona, a także montaż filmów z Waszych nagrań z wakacji i imprez. Termin i zakres ustalamy indywidualnie.','#4a4038'),
 ('prezenty-z-grawerem','Prezenty z grawerem','Imię, data albo dedykacja wypalona laserem w drewnie, szkle i stali. Na lata, nie do szuflady.','#6b4a2a'),
 ('slub-i-okazje','Ślub i okazje','Tablice powitalne, plany stołów, winietki, pamiątki komunijne i podziękowania dla rodziców.','#8a6a5a'),
 ('koszulki-kubki-gadzety','Koszulki, kubki i gadżety z nadrukiem','Koszulki i bluzy z logo lub imieniem, kubki, poduszki, torby i gadżety ze zdjęciem. Zaprojektuj sam w kreatorze albo przyślij zdjęcie lub logo – przygotujemy projekt do akceptacji.','#3d3a55'),
 ('wydruki-3d','Druk 3D na zamówienie','Części, prototypy, figurki i gadżety z PLA, PET-G, ASA, ABS, PLA-CF i TPU – z Twojego pliku albo według szkicu. Także w kilku kolorach naraz.','#2f5560'),
 ('druk-wielkoformatowy','Druk wielkoformatowy i folie','Banery, siatki, folie, naklejki po obrysie, oklejanie witryn i aut oraz litery z plotera. Drukujemy na HP Latex 375, tniemy na Summa S3.','#1f3b57'),
 ('dla-firm','Dla firm','Upominki z logo, szyldy, oznakowanie, witryny i druk. Faktura VAT, wycena w 24 h.','#2a2a2a'),
 ('salony-beauty','Salony beauty','Szyldy z lustra, bony podarunkowe, stojaki QR i komplet oznakowania gabinetu.','#a06a7a'),
 ('wspolnoty-i-spoldzielnie','Wspólnoty i spółdzielnie','Tablice przy wejściu, regulaminy, numeracja lokali i tabliczki na skrzynki – w jednym stylu dla wszystkich budynków zarządcy.','#3d5a4f'),
 ('szkoly-i-przedszkola','Szkoły i przedszkola','Od grafiki na drzwiach i banerów na ogrodzenie po plakaty grup, naklejki na okna i tabliczki sal. Projekt w cenie.','#2f6b4f'),
 ('cmentarz-i-pogrzeb','Pamięć i pogrzeb','Zdjęcia nagrobne na porcelanie, tabliczki na krzyż z pleksi, klepsydry i obrazki pamiątkowe. Pilne zamówienia wykonujemy w 24 h.','#3a3a3a'),
]
# 28.11: jedna kategoria „Koszulki, kubki i gadżety z nadrukiem” (zamiast „Sublimacja” – klient szuka produktu, nie technologii)
NADRUK='koszulki-kubki-gadzety'
# 28.11: zwykłe odbitki (D1000) i powiększenia (P9500, papiery Epson/ImPrime) osobno od fine art/Digigraphie
ODB={'odbitki-polaroid','magnesy-zdjecia'}
# styl obrazu (7.12.2026) – pole „Styl” → uwagi zamówienia, cena bez zmian
STYLES={'zdjecie-jako-obraz':['Obraz olejny','Akwarela','Szkic ołówkiem','Pop-art','Plakat retro']}
PAPERS={'odbitki-drylab':['Błyszczący (Epson)','Matowy'],'powiekszenia-zdjec':['ImPrime SM260 satyna','ImPrime MC230 mat']}
# 11.12 Artur: papiery Epson mamy tylko w arkuszach do A4 (nie z roli); role 44": ImPrime SM260 (satyna), MC230 (mat), płótno CB390, Hahnemühle Photo Rag Baryta
# 11.12 Artur: na DryLabie tylko błyszczący Epson i matowy (bez satynowego)
NSUBS=['Koszulki i odzież','Kubki','Tekstylia do domu','Gadżety']
def nsub(sl):
    if sl.startswith('mis-') or sl.startswith('podkladk'): return 'Gadżety'
    if re.search('koszul|bluz|fartuch|odziez|komin',sl): return 'Koszulki i odzież'
    if re.search('kubek|kubk|tumbler',sl): return 'Kubki'
    if re.search('koc-|recznik|poduszk|torba|skarpet|mis-|worek',sl): return 'Tekstylia do domu'
    return 'Gadżety'
SUB2CAT={'Gotowe prezenty':'gotowe-prezenty','Montaż filmów':'sesje-i-zdjecia','Na święta':'na-swieta','Pamiątki ze zdjęciem':'prezenty-ze-zdjeciem','Dla fotografów':'dla-fotografow',
 'Zwierzaki':'prezenty-z-grawerem','Dla dzieci':'prezenty-z-grawerem','Dom i dekoracje':'prezenty-z-grawerem','Zegary ścienne':'prezenty-z-grawerem',
 'Ślub i wesele':'slub-i-okazje','Komunia i chrzest':'slub-i-okazje','Pamięć':'cmentarz-i-pogrzeb',
 'Witryny i folie':'druk-wielkoformatowy','Oznakowanie pomieszczeń':'dla-firm','QR, opinie i social media':'dla-firm','Projekty i grafika':'dla-firm','Wspólnoty, szkoły, sport':'dla-firm',
 'Wspólnoty i spółdzielnie':'wspolnoty-i-spoldzielnie','Druk dla salonów':'salony-beauty',
 'Druk wielkoformatowy':'druk-wielkoformatowy','Ploter tnący':'druk-wielkoformatowy','Fine art i fotografia':'dla-fotografow',
 'Sublimacja':'koszulki-kubki-gadzety','Koszulki i odzież':'koszulki-kubki-gadzety','Szkoły i przedszkola':'szkoly-i-przedszkola','Cmentarz i pogrzeb':'cmentarz-i-pogrzeb'}
SUBNAME={'Wspólnoty, szkoły, sport':'Szkoły i kluby','Prezenty':None,'Salony beauty i firmy':None,'Pamięć':'Pamiątki'}
SALON=re.compile(r'salon|lustr|bony|higien|recepc|szyld|wizytown|lusterk|dystans|logo-na|gabinet',re.I)
FIRMA=re.compile(r'termos|statuet|kartka-drewn|pudelko|skrzynka|butelka',re.I)
IMG={'krysztal-zdjecie':'f/krysztal-para-sq','krysztal-slub':'f/krysztal-para-sq','koperta-drewniana':'f/koperta-drewniana-sq','bombka-akryl-zloty':'f/bombka-zlota-sq','krysztal-zimowy-led':'p/krysztal-k9-ze-zdjeciem','krysztal-pamiatkowy':'p/grawer-na-szkle',
 'bombka-zdjecie':'p/bombka-ze-zdjeciem','bombka-dab':'bombka/glowne','poduszka-zdjecie':'p/poduszka-ze-zdjeciem','puzzle-zdjecie':'p/puzzle-ze-zdjecia',
 'obraz-plotno':'p/obraz-na-plotnie','niesmiertelnik':'p/niesmiertelnik-ze-zdjeciem','znicz-zdjecie':'p/znicz-ze-zdjeciem','statuetka-krysztal':'p/statuetka-szklana',
 'zdjecie-na-drewnie':'p/nadruk-uv-na-drewnie','szklo-ramka-zdjecie':'p/nadruk-uv-na-szkle','tablica-wejscie-zarzadca':'p/tablica-ze-stali-nierdzewnej',
 'regulamin-porzadku':'p/tablica-dibond','znaki-zakazu':None,'numeracja-lokali':'p/tabliczka-z-numerem-domu','tabliczki-drzwi-salon':'p/tabliczka-na-drzwi',
 'napis-recepcja':'p/litery-przestrzenne','logo-na-sciane':'p/litery-przestrzenne','napis-scienny':'p/napisy-i-dekoracje-ze-sklejki','inicjal-dziecko':'p/napisy-i-dekoracje-ze-sklejki',
 'tabliczka-przedszkole':'p/tabliczka-z-imieniem','brelok-akryl-zdjecie':'p/breloki-akrylowe','odbitki-polaroid':'p/odbitki-10-15-do-15-21','fotopanel-aluminium':'p/fotoobraz-na-dibond',
 'akryl-blok-zdjecie':'p/zdjecie-na-pleksi','akryl-polaroid':'p/zdjecie-na-pleksi','dyplom-drewniany':'p/dyplomy-i-certyfikaty','oznakowanie-piwnic':'p/tabliczka-na-drzwi',
 'tablica-ogloszen':None,'tabliczki-skrzynki':'p/tabliczka-z-imieniem','bony-podarunkowe':'p/karty-pcv','kubek-termiczny-grawer':'p/termos-z-logo',
 'pakiet-budynek':'p/tablica-ze-stali-nierdzewnej','etui-telefon-uv':None,'tablica-powitalna':'p/tablica-dibond','plan-stolow':'p/tablica-dibond','zaproszenia':'p/zaproszenia',
 'kalendarz-biurkowy':'p/kalendarz-scienny-a3-2027','plakat-mapa-2d':None,'mapa-nieba':None,'wizytowki-lakier':'p/wizytowki-300-g','magnesy-zdjecia':'p/odbitki-10-15-do-15-21',
 'akryl-led-zdjecie':'p/tabliczka-akrylowa-led','kartka-drewniana':'p/nadruk-uv-na-drewnie','fotoksiazka-a5':'p/zdjecia-z-sesji-w-etui'}
imgs={f[:-4] for f in os.listdir(B+'/public/img/p') if f.endswith('.jpg') and not re.search(r'-\d+w\.', f)}
def toks(s): return set(t for t in re.split(r'[-_ ]',s.lower()) if len(t)>2)
def price(t):
    # „od 1 490 zł”, „49.2 zł”, „18,45 zł/szt”, „99 zł (2 szt.)” → pierwsza kwota w tekście
    t=re.sub(r'(?<=\d)[ \u00a0](?=\d{3}\b)','',t)
    if 'wycena' in t: return None
    m=re.search(r'(\d+(?:[.,]\d+)?)',t)
    return float(m.group(1).replace(',','.')) if m else None
def tiers(t):
    m=re.findall(r'\b([SML])\s+(\d+)',t)
    return [{'k':k,'p':int(p)} for k,p in m] if len(m)>=2 else None
def fields(r):
    s=(r['nazwa']+' '+r['warianty']+' '+r['slug']).lower(); f=[]
    if re.search(r'zdj|foto|polaroid|puzzle|obraz|plakat|okładk|bilet|litofan',s): f.append('photo')
    if re.search(r'logo|firm|salon|szyld|wizyt|bony|zarządc|ulotk|rollup',s): f.append('logo')
    if re.search(r'imi|grawer|napis|dedyk|tabli|numer|inicja|data|tekst|bombk|zawiesz|adresów|piosenk',s) or not f: f.append('text')
    if re.search(r'lista|komplet|skrzyn|lokal|winiet',s): f.append('list')
    return f
# produkty ukryte w sklepie (zostają w CSV i historii cen); 25.11.2026 – właściciel nie wykonuje szarf ani sztalug
HIDDEN={'digigraphie-edycja','bluza-z-nadrukiem','koc-ze-zdjeciem','recznik-ze-zdjeciem','fartuch-z-nadrukiem','koszulka-sportowa-sublimacja','szarfa-na-wieniec','portret-na-pogrzeb','flaga-szal-kibica','szklo-ramka-zdjecie','wianek-na-drzwi-wesolych-swiat','akryl-polaroid','przypinki-buttony','swieca-szklo-imie','zawieszka-zapachowa-auto','fine-art-druk','fine-art-rag-photographique','fine-art-bfk-rives','fine-art-baryta-photographique','fine-art-platine-fibre-rag','fine-art-epson-cotton'}  # 11.12: Canson/Epson Cotton – za dużo papierów (Artur), zostają na stanie + 2 Hahnemühle na zamówienie  # 11.12: fine-art-druk dublował karty papierów fine art (jedna cena 249 zł bez formatu i papieru) – Artur  # 9.12: świeca w szkle i zawieszka zapachowa – usunięte (Artur, audyt 48 h)  # 9.12: przypinki – brak maszyny do buttonów (wraca po zakupie, 302)  # 8.12: wianek – Artur nie ma kokardy/gałązek ze zdjęć, usunięty  # 28.11: flaga i szklana ramka – Artur ich nie robi  # 8.12: akryl-polaroid dublował akryl-plakat-filmowy (Artur)
seen=set(HIDDEN); prods=[]
order={r['slug']:i for i,r in enumerate(rows)}
KEEP_ORDER={'ulotki-reklamowe','wizytowki-firmowe','reprodukcja-obrazu'}  # warianty w kolejności z CSV (format → nakład), pierwszy = najtańszy
for r in sorted(rows,key=lambda r:(r['kategoria']!='Wspólnoty i spółdzielnie')):
    if r['slug'] in seen: continue
    seen.add(r['slug'])
    k=r['kategoria']
    if k in ('Dom i dekoracje','Dla dzieci') and re.search(r'zdj|foto|fototapet|tapeta|plakat|mapa',r['slug']+r['nazwa'].lower()): cat='prezenty-ze-zdjeciem'; sub=k
    elif k=='Prezenty': cat='prezenty-ze-zdjeciem' if re.search(r'zdj|foto|polaroid|puzzle|obraz|mapa|plakat|etui-telefon|magnes|litofan|tumbler',r['slug']+r['nazwa'].lower()) else 'prezenty-z-grawerem'; sub='Prezenty ze zdjęciem' if cat=='prezenty-ze-zdjeciem' else 'Grawer'
    elif k=='Salony beauty i firmy':
        cat='salony-beauty' if SALON.search(r['slug']) and not FIRMA.search(r['slug']) else 'dla-firm'; sub='Szyldy i logo' if cat=='salony-beauty' else 'Upominki z logo'
    else: cat=SUB2CAT.get(k,'dla-firm'); sub=SUBNAME.get(k) or k
    sl=r['slug']
    if cat=='druk-wielkoformatowy' and k=='Druk wielkoformatowy': sub='Banery i flagi' if re.search('baner|siatka',sl) else 'Plakaty i tablice' if re.search('plakat|tablica|potykacz',sl) else 'Folie i naklejki'
    if k=='Ploter tnący': sub='Litery i napisy z folii'
    if sl.startswith('oznakowanie-') and 'gabinet' in sl: sub='Oznakowanie gabinetu'
    if sl=='pieczatki-firmowe': sub='Pieczątki'
    if cat=='szkoly-i-przedszkola': sub='Wejście i ogrodzenie' if re.search('drzwi|rekrutacja|urzedowa',sl) else 'Dyplomy i odzież' if re.search('dyplom|koszulk',sl) else 'Sale i korytarze'
    if cat=='cmentarz-i-pogrzeb': sub='Na pogrzeb' if re.search('klepsydr|portret|obrazki|podziekowania|szarfa',sl) else 'Pamiątki' if re.search('krysztal|pupil',sl) else 'Na cmentarz'
    # 11.12 (decyzja Artura „jedna strona jak Fotosilesia”): fine art, oprawa i reprodukcja w jednej kategorii z odbitkami
    if cat=='dla-fotografow' or sl in ODB: cat='odbitki-zdjec'
    if cat=='odbitki-zdjec': sub='Odbitki i powiększenia' if re.search('odbitki-drylab|powieksz',sl) else 'Fine art' if re.search('^fine-art-|wydruk-probny',sl) else 'Oprawa i reprodukcja' if re.search('wydruk-w-ramie|wydruk-wystawowy|portfolio-box|reprodukcja-obrazu',sl) else 'Ze zdjęć'
    if cat=='koszulki-kubki-gadzety': sub=nsub(sl)
    if cat=='gotowe-prezenty': sub=r.get('uwagi') or 'Inne'
    if cat=='wspolnoty-i-spoldzielnie' and re.search('ppoz|alarmow',sl): sub='Ppoż. i bezpieczeństwo'
    if sl=='montaz-oznakowania': sub='Montaż'
    if cat=='na-swieta': sub='Bombki' if 'bombk' in r['slug'] else 'Kryształy' if 'kryszt' in r['slug'] else 'Kalendarze 2027' if 'kalend' in r['slug'] else 'Ozdoby 3D'
    if cat=='wspolnoty-i-spoldzielnie': sub='Pakiety' if 'pakiet' in r['slug'] else 'Tablice' if re.search('tablica|regulamin',r['slug']) else 'Tabliczki i numeracja' if re.search('skrzyn|domofon|numer',r['slug']) else 'Oznakowanie'
    if cat=='wspolnoty-i-spoldzielnie' and re.search('ppoz|alarmow',r['slug']): sub='Ppoż. i bezpieczeństwo'
    if r['slug']=='montaz-oznakowania': sub='Montaż'
    if k=='Wspólnoty, szkoły, sport' and re.search('szkol|przedszk|dyplom|medal',r['slug']+r['nazwa'].lower()): cat='szkoly-i-przedszkola'; sub='Dyplomy i odzież' if re.search('dyplom|medal',r['slug']) else 'Sale i korytarze'
    im=IMG.get(r['slug'],'')
    if im=='' :
        st=toks(r['slug'])|toks(r['nazwa']); best=max(imgs,key=lambda i:len(toks(i)&st)); im='p/'+best if len(toks(best)&st)>=2 else None
    vt=None
    for src in ('nasza_cena','warianty'):
        if '=' in r[src] and '|' in r[src]:
            vt=sorted([{'k':a.strip(),'p':float(b)} for a,b in (x.split('=') for x in r[src].split('|'))],key=lambda t:0 if r['slug'] in KEEP_ORDER else t['p'])
            if src=='warianty': r['warianty']=', '.join(t['k'] for t in vt)
            else: r['warianty']=r['warianty']
            r['nasza_cena']='od '+(('%d'%vt[0]['p']) if vt[0]['p']==int(vt[0]['p']) else ('%.2f'%vt[0]['p']).replace('.',','))+' zł'+('/szt' if re.search('odbitk',r['slug']) else '')
    r['nasza_cena']=re.sub(r'(\d+)\.(\d{1,2})(?=\s*zł)',lambda m:m.group(1)+','+m.group(2).ljust(2,'0'),r['nasza_cena'])
    p=price(r['nasza_cena'])
    unit=bool(re.search(r'/szt|/m²|/ 50|od \d+ szt',r['nasza_cena']))
    prods.append(dict(slug=r['slug'],name=r['nazwa'],cat=cat,sub=sub,variants=r['warianty'],priceText=r['nasza_cena'],price=p,tiers=vt or tiers(r['nasza_cena']),
        machine=r['maszyna'],score=float(r['ocena'] or 0),xmas=r['zdazy_na_swieta']=='tak',img=('img/'+im+'.jpg') if im else None,fields=fields(r),
        quote=p is None or cat in('wspolnoty-i-spoldzielnie',) and 'pakiet' in r['slug'], unit=unit))

# produkty z kreatorem (odzież i kubki) – projekt robi klient w kreatorze
for slug,name,pr,var,mach in [('koszulka-z-nadrukiem','Koszulka z własnym nadrukiem (zdjęcie, kolorowy nadruk)',69,'biała, poliester w dotyku jak bawełna, S–3XL, nadruk przód i tył do 40×60 cm','Epson SureColor F500 + prasa'),
    ('bluza-z-nadrukiem','Bluza z kapturem z własnym nadrukiem',149,'9 kolorów, S–3XL, przód i tył','DTF + prasa'),
    ('kubek-z-nadrukiem','Kubek ceramiczny z nadrukiem',45,'330 ml, 5 kolorów, zdjęcie, logo lub tekst','Sublimacja / GoArt UV A3')]:
    if slug in HIDDEN: continue
    prods.append(dict(slug=slug,name=name,cat=NADRUK,sub=nsub(slug),variants=var,priceText=f'{pr} zł',price=pr,tiers=None,machine=mach,score=5.0,xmas=False,img=f'img/hf/{slug}-1.jpg',fields=[],quote=False,unit=False,creatorOnly=True))
# usługi (formularz zapytania / rezerwacji zamiast koszyka); ceny „od” = najtańszy pakiet z src/data/pakiety.js
SVC_PRICE={'zdjecia-do-dokumentow':'30 zł','sesja-portretowa':'od 249 zł','sesja-rodzinna':'od 499 zł','sesja-plenerowa':'od 549 zł',
  'fotografia-produktowa':'od 35 zł/zdjęcie','fotografia-architektury':'od 449 zł','zdjecia-z-drona':'od 399 zł'}
# usługi (wycena indywidualna – formularz zapytania zamiast koszyka)
for slug,name,cat,sub,var,mach in [
    ('zdjecia-do-dokumentow','Zdjęcia do dokumentów','sesje-i-zdjecia','Zdjęcia','dowód osobisty, paszport, prawo jazdy, legitymacja, wiza – zgodnie z wymaganiami urzędów, wydruk od ręki','Studio + Epson SureLab D1000'),
    ('sesja-portretowa','Sesja portretowa','sesje-i-zdjecia','Sesje','w studiu lub w plenerze; portret indywidualny, biznesowy, na CV i LinkedIn','Studio'),
    ('sesja-rodzinna','Sesja rodzinna','sesje-i-zdjecia','Sesje','w plenerze, w studiu albo u Was w domu; z dziećmi, dziadkami i zwierzakami','Studio / plener'),
    ('sesja-plenerowa','Sesja plenerowa','sesje-i-zdjecia','Sesje','narzeczeńska, okolicznościowa, ciążowa, z pupilem – w wybranym miejscu na Śląsku','Plener'),
    ('fotografia-produktowa','Fotografia produktowa','sesje-i-zdjecia','Dla firm','packshoty na białym tle, zdjęcia aranżowane i do sklepów internetowych, Allegro i social media','Studio produktowe'),
    ('fotografia-architektury','Fotografia architektury i wnętrz','sesje-i-zdjecia','Dla firm','mieszkania na sprzedaż i wynajem, lokale, hotele, biura, realizacje wykonawców','Plener / wnętrza'),
    ('zdjecia-z-drona','Zdjęcia i filmy z drona','sesje-i-zdjecia','Dla firm','nieruchomości, inwestycje i postęp budowy, wydarzenia, krajobrazy – zgodnie z przepisami o lotach','Dron'),
    ('druk-3d-z-pliku','Druk 3D z Twojego pliku','wydruki-3d','Na zamówienie','PLA, PET-G, ASA, ABS, PLA-CF, TPU; pliki STL, 3MF, STEP, OBJ; pojedyncze sztuki i małe serie','Bambu (H2C, X1C, A2L, A1 mini)'),
    ('druk-3d-czesci-prototypy','Części zamienne i prototypy 3D','wydruki-3d','Na zamówienie','uchwyty, obudowy, zaślepki, elementy maszyn – według wzoru, zdjęcia z wymiarami albo szkicu','Bambu (H2C, X1C, A2L, A1 mini)')]:
    pt=SVC_PRICE.get(slug,'wycena')
    prods.append(dict(slug=slug,name=name,cat=cat,sub=sub,variants=var,priceText=pt,price=price(pt),tiers=None,machine=mach,score=3.0,xmas=False,img=f'img/hf/{slug}-1.jpg',fields=[],quote=True,unit=False,kind='service'))
GAL=json.load(open(B+'/src/data/gallery.json'))
# bez wpisu w gallery.json: zdjęcie img/hf/<slug>-1.jpg, jeśli istnieje (inaczej feed Google dostaje pusty image_link)
for p in prods:
    if not p.get('img') and os.path.exists(B+f"/public/img/hf/{p['slug']}-1.jpg"): p['img']=f"img/hf/{p['slug']}-1.jpg"
for p in prods:
    g=GAL.get(p['slug'])
    if g: p['img']=g['card']; p['gallery']=g['gallery']; p['score']+=1000
    elif p['img'] and '/f/' in p['img']: p['gallery']=[p['img'].replace('-sq','')]; p['score']+=900
    else: p['gallery']=[p['img']] if p['img'] else []
    if g and g.get('caps'): p['caps']=g['caps']  # podpis na zdjęciu, np. „Na zdjęciu z opcją: …” (dodatek płatny); osobny if – wcześniej psuł łańcuch if/elif i galerie zmieniały się w jedno zdjęcie -sq
# prawdziwe zdjęcia realizacji (src/data/real-photos.json) – jako pierwsze w galerii i na karcie produktu
REAL=json.load(open(B+'/src/data/real-photos.json'))
for p in prods:
    r=REAL.get(p['slug'])
    if r: p['gallery']=r+[g for g in p['gallery'] if g not in r]; p['img']=r[0]; p['real']=len(r); p['score']+=50
import sys; sys.path.insert(0,B+'/tools'); from tags import tag, facets
for p in prods:
    m=p['machine'] or ''; a=[]
    if ('F500' in m and p['slug']!='zdjecie-nagrobne-porcelana') or p['slug'] in ('koszulki-absolwent','tumbler-uv-kolor','etui-telefon-uv'): a.append(NADRUK)
    if p['slug'] in ('zegar-scienny-zdjecie','fotoblok-mdf-zdjecie','podkladki-pod-kubek-zdjecie','zdjecie-na-kamieniu','zawieszka-zapachowa-auto'): a.append('prezenty-ze-zdjeciem')
    if p['slug'] in ('worek-na-kapcie-imie','kubek-dziecko-nietlukacy'): a.append('szkoly-i-przedszkola')
    if p['slug'] in ('statuetka-akrylowa-zdjecie','zawieszka-zapachowa-auto','lampka-led-grawer'): a.append('dla-firm')
    if p['slug']=='kubek-z-nadrukiem': a.append('prezenty-ze-zdjeciem')
    if p['slug'] in ODB: a.append('prezenty-ze-zdjeciem')
    if p['slug'] in PAPERS: p['papers']=PAPERS[p['slug']]
    if p['slug'] in STYLES: p['styles']=STYLES[p['slug']]
    if re.search('Latex|Summa',m): a.append('druk-wielkoformatowy')
    if 'Bambu' in m: a.append('wydruki-3d')
    if p['slug'] in ('zawieszki-na-prezent-12','wianek-na-drzwi-wesolych-swiat','dekoracja-warstwowa-kwiat','tabliczka-listy-do-mikolaja','dekoracje-lustrzane'): a.append('gotowe-prezenty'); p.setdefault('alsoSub',{})['gotowe-prezenty']='Z drewna i lustra (laser)'
    p['also']=[x for x in a if x!=p['cat']]
    if NADRUK in p['also']: p['alsoSub']={NADRUK:nsub(p['slug'])}
    if p['slug'] in ('zegar-scienny-zdjecie','fotoblok-mdf-zdjecie','kubek-z-nadrukiem','podkladki-pod-kubek-zdjecie','zdjecie-na-kamieniu','zawieszka-zapachowa-auto'): p.setdefault('alsoSub',{})['prezenty-ze-zdjeciem']='Prezenty ze zdjęciem'
    if p['slug'] in ('worek-na-kapcie-imie','kubek-dziecko-nietlukacy'): p.setdefault('alsoSub',{})['szkoly-i-przedszkola']='Dyplomy i odzież'
    if p['slug'] in ('statuetka-akrylowa-zdjecie','zawieszka-zapachowa-auto','lampka-led-grawer'): p.setdefault('alsoSub',{})['dla-firm']='Upominki z logo'
# ——— kalkulator druku (7.12.2026): produkty od podwykonawcy z ceną z wielu opcji (format × papier × druk × folia × nakład) ———
# data/druk-online.json: ceny printnet KOŃCOWY netto → brutto = netto × marża × VAT, w górę do pełnych zł; wariant = etykiety opcji złączone „ · ”
import math
DRUK=json.load(open(B+'/data/druk-online.json',encoding='utf-8'))
def druk_key(cfg,codes):
    return ' · '.join(dict(d['opts'])[c] if d['id']!='n' else c+' szt.' for d,c in zip(cfg['dims'],codes))
for p in prods:
    cfg=DRUK['products'].get(p['slug'])
    if not cfg: continue
    dims=[d for d in cfg['dims'] if d['id']!='n']; tiers=[]; pmap={}
    for k,ns in cfg['netto'].items():
        codes=k.split('|')
        for n,v in ns.items():
            br=math.ceil(round(v*DRUK['marza']*DRUK['vat'],2))
            tiers.append({'k':druk_key(cfg,codes+[n]),'p':br}); pmap['|'.join(codes+[n])]=br
    tiers.sort(key=lambda t:t['p'])
    p['tiers']=tiers; p['price']=tiers[0]['p']; p['priceText']='od %d zł'%tiers[0]['p']; p['variants']=cfg['variants']; p['name']=cfg.get('name',p['name'])
    p['calc']=dict(dims=[dict(id=d['id'],label=d['label'],opts=[[o,o+' szt.'] for o in d['opts']] if d['id']=='n' else d['opts'],hint=d.get('hint',{}),same=d.get('same',False)) for d in cfg['dims']],
                   prices=pmap,default=cfg['def'],tpl=cfg.get('tpl'),spad=cfg.get('spad'),pages=cfg.get('strony'))
# ——— montaż filmu (8.12.2026): długość × lektor × zdjęcia → warianty (klucz = etykiety złączone „ · ”), cenę liczy serwer po kluczu ———
# ceny brutto – propozycja do akceptacji Artura; rolka 60 s gratis przy filmach 10 i 20 min
MONTAZ={'montaz-filmu':dict(dims=[
  dict(id='l',label='Długość filmu',opts=[['r','Rolka 60 s (pion 9:16) – do 30 min nagrań'],['5','Film do 5 min – do 30 min nagrań'],['10','Film do 10 min – do 1 h nagrań + rolka 60 s gratis'],['20','Film do 20 min – do 3 h nagrań + rolka 60 s gratis']]),
  dict(id='v',label='Lektor',opts=[['0','bez lektora (muzyka i napisy)'],['1','z lektorem – opowiada, co widać']]),
  dict(id='z',label='Zdjęcia',opts=[['0','tylko nagrania'],['1','ze zdjęciami i mapą trasy z GPS']])],
  base={'r':99,'5':299,'10':499,'20':799}, lektor={'r':30,'5':60,'10':80,'20':100}, zdj={'r':20,'5':40,'10':50,'20':70}, default={'l':'10','v':'0','z':'1'})}
for p in prods:
    m=MONTAZ.get(p['slug'])
    if not m: continue
    L=dict(m['dims'][0]['opts']); V=dict(m['dims'][1]['opts']); Z=dict(m['dims'][2]['opts']); tiers=[]
    for l in L:
        for v in V:
            for z in Z: tiers.append({'k':' · '.join([L[l],V[v],Z[z]]),'p':m['base'][l]+(m['lektor'][l] if v=='1' else 0)+(m['zdj'][l] if z=='1' else 0),'c':[l,v,z]})
    tiers.sort(key=lambda t:t['p'])
    p['tiers']=[{'k':t['k'],'p':t['p']} for t in tiers]; p['price']=tiers[0]['p']; p['priceText']='od %d zł'%tiers[0]['p']
    p['mont']=dict(dims=m['dims'],default=m['default'],keys={'|'.join(t['c']):t['k'] for t in tiers})
# ——— podstawki do tabliczki akrylowej (8.12.2026, decyzja Artura): rozmiar × podstawka z drewnianepodstawki.pl (cena dostawcy brutto +10%, zaokrąglona do zł);
# tylko szczelina ~3,2 mm (akryl 3 mm); niepasujące połączenia (np. 15×20 na dębie 30 cm) nie powstają – przycisk jest wtedy wyszarzony
STANDS={'akryl-plakat-filmowy':dict(label=['Rozmiar','Podstawka'],
  sizes=[['15','15×20 cm',79],['20','20×30 cm',99]],
  stands=[['0','bez podstawki',0,'15 20'],
          ['rgb','podstawka LED RGB – buk 15 cm, USB',24,'15 20'],   # p140 22,00
          ['ww','podstawka LED ciepła biel – buk 15 cm, USB',20,'15 20'],  # p139 18,10
          ['d15','dąb 15×5 cm',9,'15'],          # p178 8,40
          ['b15','buk 15×4 cm',11,'15'],         # p196 9,70
          ['d21','dąb 21×6 cm',13,'15 20'],      # p181 11,60
          ['c21','czarny dąb 21×6 cm',17,'15 20'],  # p179 15,50
          ['d30','dąb 30×6 cm – tabliczka poziomo',14,'20']],  # p177 12,90
  default={'s':'15','p':'rgb'})}
for p in prods:
    m=STANDS.get(p['slug'])
    if not m: continue
    tiers=[]
    for sv,sl,sp in m['sizes']:
        for pv,pl,pp,ok in m['stands']:
            if sv in ok.split(): tiers.append({'k':sl+' · '+pl,'p':sp+pp,'c':[sv,pv]})
    p['tiers']=[{'k':t['k'],'p':t['p']} for t in tiers]; p['price']=min(t['p'] for t in tiers); p['priceText']='od %d zł'%p['price']
    dims=[dict(id='s',label=m['label'][0],opts=[[v,l,'%d zł'%pr] for v,l,pr in m['sizes']]),
          dict(id='p',label=m['label'][1],opts=[[v,l,('+%d zł'%pr) if pr else ''] for v,l,pr,ok in m['stands']])]
    p['mont']=dict(dims=dims,default=m['default'],keys={'|'.join(t['c']):t['k'] for t in tiers})
# ——— certyfikat Digigraphie® (11.12.2026, decyzja Artura: „za certyfikat dodatkowa opłata i tyle”) – dopłata do egzemplarza,
# tylko papiery z listy Digigraphie (Hahnemühle); na stronie pole wyboru jak inne dodatki (ADDON w [slug].astro)
CERT_SUF=' + certyfikat Digigraphie®'; CERT_PLN=29
CERT={'fine-art-bawelna','fine-art-photo-rag','fine-art-william-turner','fine-art-german-etching'}
for p in prods:
    if p['slug'] in CERT and p.get('tiers') and not any(t['k'].endswith(CERT_SUF) for t in p['tiers']):
        p['tiers']=[x for t in p['tiers'] for x in (t,{'k':t['k']+CERT_SUF,'p':t['p']+CERT_PLN})]
# ——— rodzaj produktu: decyduje o polach, dodatkach prezentowych, zwrotach i tekstach „co dalej” ———
# gift  – prezent personalizowany (tekst/zdjęcie), podgląd do akceptacji, pudełko i kartka
# files – usługa z plików klienta (odbitki, druk fine art, banery, folie z gotowej grafiki), wiele i duże pliki
# b2b   – oznakowanie, szyldy, druki firmowe: projekt z logo/tekstem, bez dodatków prezentowych
# ready – gotowy towar bez personalizacji (akcesoria, gotowe znaki) – 14 dni na zwrot, dopisek opcjonalny
KIND_READY={'zawieszki-na-prezent-12','wianek-na-drzwi-wesolych-swiat','dekoracja-warstwowa-kwiat','tabliczka-listy-do-mikolaja','mechanizm-cichy','indeksy-wskazowki','zestaw-montazowy','pchac-ciagnac','folia-dekor-kropki','dystanse','piktogram-wc','piktogramy-info',
  'cyfry-zegar','dekoracje-lustrzane','smok-flexi','kliker-3d','ruchomy-szkielet','znaki-ppoz','znaki-zakazu','oznakowanie-piwnic','segregacja-odpadow',
  'instrukcja-ppoz','tablica-ogloszen','regulamin-porzadku','zegar-diy-komplet','napisy-maz-zona','topper-ihs','ihs-litery','medalik-ihs'}
KIND_FILES={'ulotki-reklamowe','wizytowki-firmowe','teczki-firmowe-a4','odbitki-drylab','powiekszenia-zdjec','fine-art-druk','fine-art-bawelna','fine-art-imprime','wydruk-w-ramie','wydruk-wystawowy','digigraphie-edycja',
  'reprodukcja-obrazu','retusz-starych-zdjec','wydruk-probny','plakat-wielkoformatowy','siatka-mesh','baner-reklamowy','baner-blockout','baner-tekstylny',
  'wydruk-backlit','folia-samoprzylepna-druk','folia-owv-witryna','tablica-pcv-dibond','naklejki-po-obrysie','fototapeta','tapeta-samoprzylepna-pasy','fotoksiazka-a5',
  'kalendarz-scienny-zdjecia','kalendarz-2027-a3','kalendarz-biurkowy','odbitki-polaroid','magnesy-zdjecia','koc-ze-zdjeciem','portfolio-box',
  'obraz-plotno','fotopanel-aluminium','folia-mrozona-nadruk','potykacz-a1','obrazki-pamiatkowe-pogrzeb','naklejki-promocyjne',
  'druk-cyfrowy-arkusz','druk-uv-na-plycie','naklejki-uv-dtf','plakat-w-ramie-owz','montaz-filmu'}
# usługi cyfrowe (8.12.2026): gotowy plik linkiem – dostawa „Plik do pobrania” 0 zł (api/checkout.php sprawdza, że cały koszyk jest cyfrowy)
DIGITAL={'montaz-filmu'}
KIND_B2B_CATS={'dla-firm','salony-beauty','druk-wielkoformatowy','wspolnoty-i-spoldzielnie','szkoly-i-przedszkola'}
# ile zdjęć zwykle potrzeba (opis przy polu plików)
MANY={'fotoksiazka-a5':'24–48 zdjęć','kalendarz-scienny-zdjecia':'13 zdjęć (12 miesięcy + okładka)','kalendarz-2027-a3':'13 zdjęć','kalendarz-biurkowy':'13 zdjęć',
  'magnesy-zdjecia':'9 zdjęć','odbitki-polaroid':'tyle zdjęć, ile odbitek','koc-ze-zdjeciem':'do 12 zdjęć do kolażu','portfolio-box':'20 zdjęć',
  'odbitki-drylab':'tyle zdjęć, ile odbitek (możesz wysłać nawet kilkaset)','montaz-filmu':'nagrania i zdjęcia z wyjazdu','obrazki-pamiatkowe-pogrzeb':'1 zdjęcie + treść'}
for p in prods:
    s_=p['slug']
    if p.get('kind')=='service': continue
    if s_ in KIND_READY or p['cat']=='gotowe-prezenty': p['kind']='ready'; p['fields']=['note']
    elif s_ in KIND_FILES or s_.startswith('fine-art-'):
        p['kind']='files'; p['fields']=['files']+(['text'] if s_ in ('obrazki-pamiatkowe-pogrzeb','kalendarz-scienny-zdjecia','kalendarz-2027-a3') else [])
    elif p.get('creator'): p['kind']='gift'
    elif p['cat'] in KIND_B2B_CATS: p['kind']='b2b'
    else: p['kind']='gift'
    if s_ in MANY: p['many']=MANY[s_]
    if s_ in DIGITAL: p['digital']=True
    if s_=='reprodukcja-obrazu': p['repro']=True; p['fields']=[]  # klient przynosi obraz – bez wgrywania plików
for p in prods:
    p['tags']=tag(p)
    if p.get('kind')=='ready': p['tags']['pers']=[]  # gotowe – bez personalizacji

# ——— historia cen (Omnibus) i promocja z src/data/config.js ———
import datetime as _dt
try:
    from zoneinfo import ZoneInfo; TODAY=_dt.datetime.now(ZoneInfo('Europe/Warsaw')).date()
except Exception: TODAY=_dt.date.today()
if os.environ.get('AIP_TODAY'): TODAY=_dt.date.fromisoformat(os.environ['AIP_TODAY'])
base_price=lambda p: (p['tiers'][0]['p'] if p['tiers'] else p['price'])
HP=B+'/data/price-history.json'
H=json.load(open(HP)) if os.path.exists(HP) else {}
for p in prods:
    bp=base_price(p)
    if bp is None: continue
    h=H.setdefault(p['slug'],[])
    if not h or h[-1][1]!=bp: h.append([TODAY.isoformat(),bp])
open(HP,'w').write('{\n'+',\n'.join(json.dumps(k)+': '+json.dumps(v) for k,v in sorted(H.items()))+'\n}\n')
CJ=open(B+'/src/data/config.js',encoding='utf-8').read()
m=re.search(r'export const PROMO = \{(.*?)\n\};',CJ,re.S)
PR=None
if m:
    body=m.group(1); g=lambda k: re.search(k+r":\s*'([^']*)'",body).group(1)
    PR=dict(on='on: true' in body,pct=float(re.search(r'pct:\s*([\d.]+)',body).group(1)),start=g('from'),until=g('until'),name=g('name'),slugs=json.loads(re.search(r'slugs:\s*(\[.*?\])',body,re.S).group(1)),extra=json.loads(re.search(r'extra:\s*(\{.*?\})',body,re.S).group(1)) if re.search(r'extra:\s*\{',body) else {})
def low30(slug,start):
    h=sorted(H.get(slug,[])); s=_dt.date.fromisoformat(start); ws=(s-_dt.timedelta(days=30)).isoformat(); st=s.isoformat()
    eff=[pr for d,pr in h if d<=ws][-1:]+[pr for d,pr in h if ws<d<=st]
    return min(eff) if eff else (h[0][1] if h else None)
if PR and PR['on'] and PR['start']<=TODAY.isoformat()<=PR['until']:
    for p in prods:
        if (p['slug'] in PR['slugs'] or p['slug'] in PR['extra']) and base_price(p):
            pct=float(PR['extra'].get(p['slug'],PR['pct'])); k=1-pct/100
            lo=low30(p['slug'],PR['start'])
            # Omnibus: produkt już był w promocji −pct% przed pogłębieniem obniżki → najniższa cena z 30 dni = cena po tamtym rabacie
            if p['slug'] in PR['slugs'] and pct>PR['pct'] and lo: lo=min(lo,round(base_price(p)*(1-PR['pct']/100),2))
            p['promo']=dict(pct=int(pct) if pct==int(pct) else pct,k=k,until=PR['until'],name=PR['name'],low30=lo,regular=base_price(p))
            p['tags']['promo']=['5']; p['score']+=1500
    print('promocja aktywna:',sum('promo' in p for p in prods),'produktów do',PR['until'])
else: print('promocja nieaktywna')
prods.sort(key=lambda p:-p['score'])
cats=[dict(slug=s,name=n,lead=l,color=c,subs=[x for x in NSUBS if any((p['cat']==s and p['sub']==x) or p.get('alsoSub',{}).get(s)==x for p in prods)] if s==NADRUK else sorted({p['sub'] for p in prods if p['cat']==s}|{p['alsoSub'][s] for p in prods if s in p.get('alsoSub',{})}),count=sum(p['cat']==s or s in p.get('also',[]) for p in prods)) for s,n,l,c in CATS]
json.dump(dict(cats=cats,products=prods,facets=facets()),open(B+'/src/data/catalog.json','w'),ensure_ascii=False,indent=0)
for c in cats: print(c['slug'],c['count'],c['subs'])
print(len(prods),'z ceną',sum(p['price'] is not None for p in prods),'ze zdjęciem',sum(bool(p['img']) for p in prods))
print([ (p['slug'],p['priceText']) for p in prods if p['price'] is None][:40])
