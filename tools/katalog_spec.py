# Opisy techniczne produktów do katalogu A4 (tools/katalog_a4.py): materiał, wykonanie, trwałość i pielęgnacja.
# Własne teksty na podstawie danych sklepu (catalog.json: nazwa, warianty, maszyna) i wiedzy o materiałach –
# bez kopiowania opisów marketingowych xTool / Atomm. Reguły sprawdzane po kolei, dla każdego pola wygrywa pierwsza pasująca.
import re

# (wzorzec na „slug nazwa warianty” małymi literami, wzorzec na maszynę albo None, pole, tekst)
#   pola: mat = materiał, tech = jak wykonujemy, care = trwałość i pielęgnacja
R = [
    # ——— szkło kryształowe ———
    (r'\bk5\b', None, 'mat', 'Szkło kryształowe K5 szlifowane w kształt diamentu – fasety rozszczepiają światło jak w biżuterii.'),
    (r'\bk9\b', None, 'mat', 'Szkło optyczne K9 – bezbarwne, bez pęcherzy i smug, z polerowanymi ścianami i ostrymi krawędziami.'),
    (r'medale', None, 'mat', 'Medal ze szkła kryształowego w złotej metalowej ramce, ze wstążką.'),
    (r'kryszta|krysztal', None, 'mat', 'Bryła ze szkła kryształowego – bezbarwna, z polerowanymi ścianami.'),
    (r'kryszta|krysztal', None, 'tech', 'Laser UV 5 W skupia wiązkę w środku szkła i tworzy tysiące mikroskopijnych punktów, które razem dają biały obraz 3D. Powierzchnia zostaje gładka – grawer jest zamknięty w szkle.'),
    (r'kryszta|krysztal', None, 'care', 'Grawer nie ściera się i nie blaknie. Szkło przecieraj miękką ściereczką; podstawka LED (gdzie jest) zasilana z USB, ciepłe światło od dołu.'),
    (r'medale', None, 'tech', 'Logo, nazwę zawodów i miejsce grawerujemy laserem na szkle medalu – grawer jest matowo-biały.'),
    # ——— kamień ———
    (r'zdjecie-na-kamieniu', None, 'mat', 'Płytka kamienna z naturalną krawędzią i jasną powłoką do sublimacji, na stojaku.'),
    (r'lupek|łupek|kamien-pamieci', None, 'mat', 'Naturalny łupek – grafitowy kamień o ręcznie łupanej, nierównej krawędzi; każda płytka jest trochę inna.'),
    (r'lupek|łupek|kamien-pamieci', None, 'tech', 'Laser CO₂ rozjaśnia powierzchnię kamienia: grawer jest jasnoszary i matowy na ciemnym tle, zdjęcie odwzorowane rastrem drobnych punktów.'),
    (r'lupek|łupek|kamien-pamieci', None, 'care', 'Łupek nie boi się wody ani mrozu, grawer nie ściera się. Kurz zmyjesz wilgotną ściereczką.'),
    # ——— drewno ———
    (r'deska-do-krojenia', None, 'mat', 'Lite drewno bukowe albo dębowe – twarde, o wyraźnym usłojeniu.'),
    (r'deska-do-krojenia', None, 'care', 'Kroić po stronie bez graweru. Myć ręcznie, nie w zmywarce; co jakiś czas natrzeć olejem spożywczym.'),
    (r'warstw', None, 'mat', 'Kilka warstw sklejki w różnych odcieniach drewna, sklejanych ręcznie – daje efekt głębi 3D.'),
    (r'sklejk', None, 'mat', 'Sklejka – cienkie warstwy drewna sklejone na krzyż: lekka, sztywna i nie paczy się jak lite drewno.'),
    (r'skóra|skora', None, 'mat', 'Drewno lub skóra – laser wypala w nich ciemny, lekko wklęsły grawer.'),
    (r'\bdąb|\bdab|\bbuk|orzech|sosn|drewn', r'CO₂', 'mat', 'Naturalne drewno – usłojenie i odcień są inne na każdym egzemplarzu.'),
    # ——— lustra, pleksi, laminat ———
    (r'lustr|złot.*plexi|zloty', r'CO₂', 'mat', 'Akryl lustrzany (pleksi z warstwą lustrzaną) – złoty, srebrny lub różowy; lekki i nie tłucze się jak szkło.'),
    (r'lustr', r'CO₂', 'care', 'Mocujemy na taśmie dwustronnej, dystansach lub podstawce. Czyść miękką, wilgotną ściereczką – bez środków z alkoholem i amoniakiem, które matowią akryl.'),
    (r'laminat grawer', None, 'mat', 'Laminat grawerski – dwuwarstwowe tworzywo: cienka kolorowa warstwa wierzchnia na kontrastowym rdzeniu.'),
    (r'laminat grawer', None, 'tech', 'Laser zdejmuje wierzchnią warstwę i odsłania rdzeń – napis jest w materiale, a nie na nim, więc się nie zetrze.'),
    (r'lampka-led|akryl-led', None, 'mat', 'Przezroczysta pleksi 3–5 mm na drewnianej podstawce z diodami LED.'),
    (r'lampka-led|akryl-led', None, 'tech', 'Światło z podstawki wpada w krawędź płyty i rozświetla każdy grawerowany punkt – napis i rysunek świecą, a reszta pleksi pozostaje przejrzysta.'),
    (r'akryl-blok|blok akryl', None, 'mat', 'Gruby blok akrylowy 15–20 mm z polerowanymi krawędziami.'),
    (r'akryl-blok|blok akryl', None, 'tech', 'Drukujemy od tyłu, w lustrzanym odbiciu – zdjęcie oglądasz przez grubą przejrzystą płytę, co daje efekt głębi.'),
    (r'statuetka-akrylowa', None, 'mat', 'Akryl 2 cm z polerowanymi krawędziami i pełnokolorowym nadrukiem.'),
    (r'plexi|pleksi|akryl', None, 'mat', 'Pleksi (akryl PMMA) – przejrzysta jak szkło, ale lżejsza i odporna na stłuczenie; bezbarwna, mleczna, biała lub czarna według wariantu.'),
    # ——— metal ———
    (r'wizytowki-metalowe', None, 'mat', 'Aluminium w formacie karty płatniczej 85×54 mm, z czarną błyszczącą lub matową powłoką.'),
    (r'wizytowki-metalowe', None, 'tech', 'Laser zdejmuje powłokę i odsłania srebrny metal – kontrastowy, trwały napis, który nie zetrze się w portfelu.'),
    (r'otwieracz', None, 'mat', 'Stal z czarną powłoką w rozmiarze karty 85×54 mm – mieści się w portfelu.'),
    (r'termos|kubek-termiczny', None, 'mat', 'Stal nierdzewna z malowaną powłoką, izolacja próżniowa.'),
    (r'termos|kubek-termiczny', None, 'tech', 'Laser zdejmuje farbę i odsłania błyszczącą stal – grawer jest srebrny na kolorowym tle i nie zetrze się.'),
    (r'termos|kubek-termiczny', None, 'care', 'Myj ręcznie – zmywarka szkodzi uszczelkom i powłoce.'),
    (r'dlugopis', None, 'mat', 'Metalowy długopis z lakierowaną obudową.'),
    (r'dlugopis-led', None, 'tech', 'Laser zdejmuje lakier, a dioda w środku podświetla grawer po włączeniu.'),
    (r'dlugopis', None, 'tech', 'Laser zdejmuje lakier i odsłania jasny metal – logo jest wyraźne i nie ściera się w dłoni.'),
    (r'moneta', None, 'mat', 'Metalowa moneta Ø ok. 40 mm (wariant mosiężny lub cynkowy) w przezroczystej kapsule.'),
    (r'tablica-urzedowa', None, 'mat', 'Stal szczotkowana lub akryl, montaż na dystansach.'),
    (r'stal|naszyjnik|bransoletk|adresowk|niesmiertelnik', r'MOPA', 'mat', 'Stal nierdzewna – nie rdzewieje i nie boi się wody ani potu.'),
    (r'czarn', r'MOPA', 'tech', 'Laser MOPA 60 W zdejmuje czarną powłokę i odsłania jasną stal; na stali bez powłoki zmienia strukturę powierzchni i grawer jest ciemny. To nie farba – nie zetrze się i nie wyblaknie.'),
    # ——— szkło użytkowe ———
    (r'swieca', None, 'mat', 'Szklany pojemnik ze świecą z wosku sojowego.'),
    (r'karafk|kieliszk|kufel|szklank|lampion|butelk', None, 'mat', 'Szkło – grawer laserowy matowi powierzchnię, rysunek jest mlecznobiały jak piaskowany.'),
    (r'karafk|kieliszk|kufel|szklank|butelk', r'RA3', 'tech', 'Laser xTool z przystawką obrotową RA3 obraca naczynie podczas graweru – napis może biec dookoła.'),
    (r'karafk|kieliszk|kufel|szklank', None, 'care', 'Grawer jest trwały i nie zmywa się; dla długiej urody szkła polecamy mycie ręczne.'),
    # ——— sublimacja ———
    (r'kubek-magiczny', None, 'mat', 'Kubek ceramiczny 330 ml z czarną powłoką termoczułą.'),
    (r'kubek-magiczny', None, 'tech', 'Zdjęcie wtapiamy w powłokę prasą. Na zimno kubek jest czarny, po nalaniu gorącego napoju powłoka robi się przezroczysta i pokazuje zdjęcie.'),
    (r'kubek-magiczny', None, 'care', 'Tylko mycie ręczne, bez mikrofalówki – powłoka termoczuła nie lubi zmywarki.'),
    (r'zloty-rant', None, 'care', 'Złoty rant jest metaliczny – nie wkładać do mikrofalówki; polecamy mycie ręczne.'),
    (r'kubek-szklany', None, 'mat', 'Szkło satynowe (mrożone) 330 ml z powłoką do sublimacji.'),
    (r'kubek-dziecko', None, 'mat', 'Lekki kubek z tworzywa polimerowego 300 ml – nie tłucze się.'),
    (r'kubek', r'F500|Sublimacja', 'mat', 'Kubek ceramiczny z powłoką do sublimacji.'),
    (r'kubek', r'F500|Sublimacja', 'care', 'Nadruk jest wtopiony w powłokę; dla długiej żywości kolorów polecamy mycie ręczne.'),
    (r'fotopanel-aluminium|tabliczka-aluminium', None, 'mat', 'Płyta aluminiowa z powłoką do sublimacji (tabliczka – ChromaLuxe Outdoor do montażu na zewnątrz).'),
    (r'porcelan', None, 'mat', 'Porcelanowy medalion z powłoką odporną na mróz i słońce, z klejem do kamienia w komplecie.'),
    (r'fotoblok|podkladki-pod-kubek|zegar-scienny', None, 'mat', 'Płyta MDF z białą błyszczącą powłoką do sublimacji.'),
    (r'zegar', None, 'care', 'Cichy, płynny mechanizm (bez tykania) na baterię.'),
    (r'kafel', None, 'mat', 'Płytka ceramiczna 20×20 cm z błyszczącą powłoką, na drewnianym stojaku.'),
    (r'puzzle-zdjecie', None, 'mat', 'Puzzle z tektury z powłoką do sublimacji, w pudełku.'),
    (r'zawieszka-zapach', None, 'mat', 'Filc zapachowy z nadrukiem z obu stron.'),
    (r'podkladka-pod-mysz', None, 'mat', 'Tkanina poliestrowa na antypoślizgowej gumie, z obszytą krawędzią.'),
    (r'odblask', None, 'mat', 'Materiał odblaskowy z nadrukiem w pełnym kolorze.'),
    (r'koszulk|komin|worek|torba|skarpet|poduszk|sciereczk|mis-z', r'F500|Sublimacja', 'mat', 'Poliester (albo mieszanka z jego przewagą) w białym lub jasnym kolorze – sublimacja barwi tylko włókno poliestrowe.'),
    (r'koszulk|komin|worek|torba|skarpet|poduszk|mis-z', r'F500|Sublimacja', 'care', 'Nadruk jest w włóknie – nie pęka, nie odkleja się i nie czuć go pod palcami. Prać w 30–40 °C na lewej stronie, bez wybielacza.'),
    # ——— druk UV na przedmiotach ———
    (r'bidon|tumbler', None, 'mat', 'Stal nierdzewna.'),
    (r'bidon|tumbler', None, 'tech', 'Drukarka UV z przystawką obrotową drukuje dookoła: biały podkład, kolor i lakier – nadruk jest lekko wypukły, w pełnym kolorze.'),
    (r'bidon|tumbler|swieca', None, 'care', 'Myj ręcznie, bez ostrych gąbek i zmywarki.'),
    (r'etui', r'GoArt', 'mat', 'Etui z tworzywa do popularnych modeli iPhone i Samsung.'),
    (r'zdjecie-na-drewnie', None, 'mat', 'Płyta z naturalnego drewna – w jasnych partiach zdjęcia może prześwitywać usłojenie.'),
    (r'fotoluminesc|ppoz|ewakuac', None, 'mat', 'Płyta PCV lub fotoluminescencyjna (świeci w ciemności po naświetleniu), wzory zgodne z Polską Normą.'),
    (r'korkow', None, 'mat', 'Tablica korkowa w ramie aluminiowej z nadrukowanym nagłówkiem.'),
    (r'dibond|pcv', r'GoArt|Latex', 'mat', 'PCV spienione 3–5 mm (lekkie i sztywne – do wnętrz) albo Dibond 3 mm (kompozyt dwóch blach aluminiowych – sztywny, na zewnątrz).'),
    # ——— druk 3D ———
    (r'petg', r'Bambu', 'mat', 'PETG – wytrzymałe tworzywo odporne na wodę i słońce.'),
    (r'flexi|giętk|gietk|ruchom|przegub', r'Bambu', 'mat', 'PLA drukowane z ruchomymi przegubami w jednym kawałku – nic nie trzeba składać.'),
    (r'litofan', None, 'mat', 'Litofania z białego tworzywa: zdjęcie zapisane w grubości ścianki – podświetlone pokazuje obraz w odcieniach szarości.'),
    (r'druk-3d-z-pliku|czesci-prototyp', None, 'mat', 'PLA, PET-G, ASA, ABS, PLA-CF (z włóknem węglowym) albo elastyczny TPU – dobieramy do zastosowania.'),
    (r'.', r'Bambu', 'mat', 'PLA – sztywne tworzywo z surowców roślinnych, w wielu kolorach.'),
    (r'.', r'Bambu', 'tech', 'Drukarki Bambu Lab (FDM) układają warstwy ok. 0,1–0,2 mm z roztopionego filamentu; system AMS zmienia kolory w trakcie druku. Delikatne linie warstw to cecha druku 3D.'),
    (r'.', r'Bambu', 'care', 'PLA mięknie w ok. 55–60 °C – nie zostawiaj wydruku w nagrzanym aucie ani na kaloryferze. Drobne elementy – nie dla dzieci do 3 lat.'),
    # ——— wielki format i folie ———
    (r'fototapet', None, 'mat', 'Flizelina bez PCV – oddycha, klej nakłada się na ścianę, a przy remoncie tapetę zdejmuje się na sucho w całych brytach.'),
    (r'plotno|płótn', None, 'mat', 'Płótno naciągnięte na drewniane krosno, gotowe do powieszenia.'),
    (r'mesh', None, 'mat', 'Siatka mesh 270 g – przepuszcza wiatr, do wieszania na rusztowaniach i ogrodzeniach.'),
    (r'frontlit|baner-rekla|baner-rekrut', None, 'mat', 'Baner frontlit 510 g z PCV, zgrzewany brzeg i metalowe oczka.'),
    (r'tekstyl', None, 'mat', 'Tkanina poliestrowa – lekka, nie gniecie się, z obszyciem.'),
    (r'easy stick|tapeta-samo', None, 'mat', 'Samoprzylepna folia ścienna Easy Stick – przykleja się bez kleju i daje się odkleić.'),
    (r'magnes-na-samochod', None, 'mat', 'Folia magnetyczna 0,8 mm z nadrukiem i laminatem.'),
    (r'owv|witryna', r'Latex', 'mat', 'Folia OWV (perforowana) – z zewnątrz widać grafikę, od środka widok na ulicę.'),
    (r'antypośl|podłog|podlog', None, 'mat', 'Folia z laminatem antypoślizgowym do naklejenia na podłogę.'),
    (r'.', r'Latex', 'tech', 'HP Latex 375 drukuje wodnymi tuszami lateksowymi do 1,6 m szerokości: wydruk jest suchy i bez zapachu od razu po wyjściu z maszyny (można go wieszać w salach i pokojach dzieci), odporny na wodę, ścieranie i słońce. Kolory prowadzi RIP Caldera.'),
    (r'.', r'Summa', 'tech2', 'Docinamy na ploterze Summa S3 – system OPOS odczytuje znaczniki z wydruku i tnie dokładnie po obrysie grafiki.'),
    (r'mrożon|mrozon|szronion', None, 'mat', 'Folia mrożona (imitacja szkła piaskowanego) – przepuszcza światło, ale zasłania widok.'),
    (r'.', r'^Summa', 'mat', 'Folia samoprzylepna w kolorze (np. Oracal 641 do wnętrz, 651 na zewnątrz i na auto), także złota i lustrzana.'),
    (r'.', r'^Summa', 'tech', 'Ploter Summa S3 wycina kontur liter nożem, nadmiar folii ręcznie wybieramy, a na wierzch kładziemy folię transportową – cały napis przykleja się za jednym razem, bez tła.'),
    (r'uv-dtf', None, 'mat', 'Naklejka transferowa z warstwą kleju – trzyma się szkła, metalu, plastiku, drewna i lakieru; odporna na wodę i ścieranie.'),
    (r'uv-dtf', None, 'tech', 'Drukujemy na folii z klejem: biały podkład, kolor i lakier, potem przykrywamy folią transferową. Po naklejeniu zostaje sama grafika – bez tła i bez obrysu.'),
    # ——— fine art, foto, druk cyfrowy ———
    (r'.', r'P9500', 'tech', 'Epson SureColor P9500 – 12 tuszów pigmentowych UltraChrome PRO12, druk do 44" (112 cm). Kolor ustawiamy na skalibrowanym monitorze EIZO ColorEdge CG319X z profilem ICC papieru, przez RIP Mirage.'),
    (r'.', r'P9500', 'care', 'Tusze pigmentowe są archiwalne: za szkłem i z dala od słońca wydruk zachowuje kolory przez dziesięciolecia. Papier bawełniany dotykaj w rękawiczkach, przechowuj płasko lub w tubie.'),
    (r'.', r'D1000', 'tech', 'Epson SureLab D1000 – profesjonalny DryLab: odbitki tuszowe na papierze fotograficznym Epson (błyszczący, satynowy lub matowy), bez chemii tradycyjnego labu.'),
    (r'.', r'Xerox', 'tech', 'Xerox C75 – cyfrowa maszyna produkcyjna na papierach do 300 g; finiszer zszywa, składa i robi broszury. Krótkie nakłady od 1 sztuki.'),
    (r'.', r'podwykonawca', 'tech', 'Drukujemy u sprawdzonego partnera (druk offsetowy i cyfrowy); my sprawdzamy plik, pilnujemy kolorów i wysyłamy.'),
    (r'.', r'flex', 'mat', 'Koszulki, bluzy i fartuchy bawełniane lub poliestrowe; także odzież powierzona przez klienta.'),
    (r'.', r'flex', 'tech', 'Logo wycinamy ploterem z folii flex, wybieramy nadmiar i wprasowujemy prasą termotransferową w ok. 150 °C. Nadruk jest elastyczny i nie pęka przy rozciąganiu.'),
    (r'.', r'flex', 'care', 'Prać na lewej stronie w 40 °C, nie prasować bezpośrednio po nadruku.'),
    (r'.', r'Studio|Plener|Dron', 'tech', 'Fotografujemy aparatem Sony A7R V (61 Mpx) z obiektywami G Master, obróbka na skalibrowanym monitorze EIZO; zdjęcia z drona – zgodnie z przepisami ULC.'),
    (r'.', r'^projekt', 'tech', 'Projekt graficzny przygotowany w pracowni – pliki PNG, SVG i PDF do druku i internetu.'),
    # ——— materiały – reguły zapasowe (wg maszyny) ———
    (r'pieczat', None, 'mat', 'Gumka tekstowa grawerowana laserem, w obudowie automatycznej lub drewnianej; tusz w wybranym kolorze.'),
    (r'wylewan', None, 'mat', 'Folia samochodowa wylewana – cienka i elastyczna, dopasowuje się do przetłoczeń karoserii; z laminatem.'),
    (r'przypink|button', None, 'mat', 'Metalowy button z przezroczystą folią ochronną, z agrafką lub magnesem.'),
    (r'magnes', None, 'mat', 'Zdjęcia na elastycznej folii magnetycznej.'),
    (r'lakier-3d|lakier wybi', None, 'mat', 'Kreda 350 g z laminatem; na logo wypukły, błyszczący lakier wybiórczy 3D nakładany drukarką UV.'),
    (r'montaz-filmu', None, 'mat', 'Twoje nagrania z telefonu, aparatu, kamery sportowej lub drona.'),
    (r'montaz-filmu', None, 'tech', 'Montaż na Macu Studio: wybór ujęć, wyrównanie kolorów, muzyka, napisy i mapa trasy z GPS. Gotowy film MP4 (do 4K) dostajesz linkiem.'),
    (r'.', r'^zakup', 'mat', 'Akcesoria montażowe do naszych tabliczek, folii i zegarów.'),
    (r'.', r'P9500', 'mat', 'Papier fotograficzny lub fine art według wariantu – do każdego papieru mamy osobny profil ICC.'),
    (r'.', r'Latex.*Summa', 'mat', 'Folia samoprzylepna biała lub przezroczysta z laminatem (mat albo połysk), który chroni nadruk przed ścieraniem i słońcem.'),
    (r'.', r'Latex', 'mat', 'Papier, folia, baner lub tkanina – materiał dobieramy do miejsca: wnętrze, witryna albo zewnątrz.'),
    (r'.', r'D1000', 'mat', 'Papier fotograficzny Epson (błyszczący, satynowy lub matowy) albo karton – według opisu produktu.'),
    (r'.', r'Xerox', 'mat', 'Papiery kredowe (mat lub błysk), offsetowe, ozdobne i karton do 300 g; uszlachetnienia według wariantu: laminat soft touch, lakier wybiórczy UV, złocenie.'),
    (r'.', r'CO₂.*GoArt|GoArt.*CO₂', 'mat', 'Pleksi (akryl PMMA) biała, czarna lub bezbarwna, także lustrzana – według wariantu.'),
    (r'.', r'GoArt', 'mat', 'PCV, Dibond lub pleksi – sztywne, lekkie i łatwe do umycia; dobieramy do miejsca montażu.'),
    (r'.', r'CO₂', 'mat', 'Drewno, sklejka, akryl lub skóra – według wariantu.'),
    # ——— techniki ogólne (wg maszyny) ———
    (r'.', r'MOPA', 'tech', 'Laser MOPA 60 W (światłowodowy) zmienia strukturę powierzchni metalu: grawer jest ciemny lub satynowy – to nie farba, więc nie zetrze się i nie wyblaknie. Zdjęcie odwzorowujemy rastrem z drobnych punktów.'),
    (r'.', r'F500|Sublimacja', 'tech', 'Epson F500 drukuje na papierze transferowym, a w prasie (ok. 200 °C) tusz zamienia się w gaz i wnika w powłokę lub włókno – nadruk jest wtopiony, nie łuszczy się i nie pęka.'),
    (r'.', r'GoArt.*CO₂|CO₂.*GoArt', 'tech', 'Laser CO₂ wycina kształt z dokładnością do ułamka milimetra, a drukarka UV GoArt dodaje kolor: biały podkład, CMYK i lakier, utwardzane lampą UV. Na przezroczystej pleksi drukujemy zwykle od spodu – nadruk chroni sama płyta.'),
    (r'.', r'GoArt', 'tech', 'Drukarka UV GoArt nanosi tusz utwardzany lampą UV: biały podkład, kolor (CMYK) i opcjonalnie lakier. Nadruk jest odporny na wodę i zarysowania; na przezroczystym materiale drukujemy zwykle od spodu.'),
    (r'.', r'CO₂|xTool X1$', 'tech', 'Laser CO₂ xTool X1 wycina kształty z dokładnością do ułamka milimetra i wypala grawer – napis jest w materiale, nie odpada i nie blaknie jak nadruk.'),
]

def spec(p):
    t = ' '.join([p.get('slug') or '', p.get('name') or '', p.get('variants') or '']).lower()
    m = p.get('machine') or ''
    out = {}
    for rx, mrx, f, txt in R:
        if f in out: continue
        if re.search(rx, t) and (mrx is None or re.search(mrx, m)):
            out[f] = txt
    return out
