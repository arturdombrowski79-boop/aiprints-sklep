// Papiery fine art na /dla-fotografow. Ceny formatów biorą się z catalog.json (slug) – te same liczy serwer.
// stock: formaty dostępne od ręki mimo order (German Etching – arkusze A3+ kupione 30.11).
// Ceny papierów na zamówienie (Artur 30.11): A4 35 zł, A3 59 zł (odpad arkusza/rolki + tusz); A2–A0 bez zmian.
// order: true = papieru nie ma w pracowni (Artur, 30.11: na miejscu Photo Rag Baryta i ImPrime) – sprowadzamy na zamówienie, +2–4 dni.
// Koszt papieru: centrumpapieru.pl, rola 44" (1118 mm), stan 27.11.2026 – cena wydruku proporcjonalna do Photo Rag Baryta.
// digi: papier, którego używamy do edycji Digigraphie® (lista Epson – potwierdzamy przy zamówieniu edycji).
// 11.12 (Artur): za dużo papierów – zostają te na stanie (Photo Rag Baryta, German Etching A4–A3, ImPrime) + 2 Hahnemühle na zamówienie z Centrum Papieru (Photo Rag 308, William Turner). Canson i Epson Cotton usunięte.
// ZASADA (Artur 11.12): przy każdym papierze pełny opis wg karty Centrum Papieru (centrumpapieru.pl) – skład, gramatura, grubość, powierzchnia, biel, pH, OBA, archiwalność, zastosowania.
// spec = parametry z karty CP (fakty), about = pełny opis własnymi słowami (nie kopiujemy tekstu sklepu 1:1).
export const PAPERS = [
  {
    slug: 'fine-art-bawelna', group: 'baryt', name: 'Hahnemühle Photo Rag Baryta', g: 315, base: '100% bawełna + baryt', surface: 'połysk barytowy', white: 'jasna biel', digi: true, star: true,
    lead: 'Najgłębsza czerń, jaką da się uzyskać w druku pigmentowym.',
    desc: 'Bawełniany papier muzealny z warstwą siarczanu baru – wygląda i pachnie jak klasyczna odbitka barytowa z ciemni, ale ma trwałość papieru bawełnianego. Lekki połysk daje bardzo szeroką tonalność, a czerń jest gęsta i aksamitna.',
    best: 'fotografia czarno-biała, portret, reportaż, edycje kolekcjonerskie',
    roll: 'rola 44" (1118 mm) × 12 m – w pracowni',
    about: 'Photo Rag Baryta łączy luksusowy papier bawełniany z tradycją barytowych papierów fotograficznych z ciemni – stąd nazwa od siarczanu baru w powłoce. To biały papier ze 100% bawełny, wytwarzany bez kwasów i bez wybielaczy optycznych, spełniający najwyższe normy archiwalne. Ma charakterystyczną, delikatną teksturę i lekki połysk, bardzo szeroki gamut barw i najgłębszą czerń wśród papierów fine art – dlatego jest jednym z najczęściej wybieranych papierów do portretu i fotografii czarno-białej, a w fotografii kolekcjonerskiej zastępuje klasyczne papiery ciemniowe. Powierzchnia jest wrażliwa na ścieranie, więc wydruk pakujemy w archiwalną kopertę lub teczkę, a do oprawy polecamy taśmy i kleje klasy archiwalnej.',
    spec: [['Skład', '100% bawełna, powłoka z siarczanem baru'], ['Gramatura', '315 g/m²'], ['Grubość', '0,39 mm'], ['Powierzchnia', 'błyszcząca (barytowy połysk), delikatna tekstura'], ['Biel', '91% (ISO 11475, D65 2°)'], ['Nieprzezroczystość', '97% (ISO 2471)'], ['pH', '8 (DIN 53124)'], ['Bezkwasowy', 'tak'], ['Wybielacze optyczne (OBA)', 'brak'], ['Schnięcie', 'szybkoschnący'], ['Tusze', 'pigmentowe i wodne'], ['Przechowywanie', 'wilgotność 35–65%, 10–30 °C, w archiwalnych kopertach i pudłach']],
  },
  {
    slug: 'fine-art-photo-rag', order: true, group: 'mat', name: 'Hahnemühle Photo Rag', g: 308, base: '100% bawełna', surface: 'gładki mat, delikatna struktura filcu', white: 'jasna biel', digi: true,
    lead: 'Najpopularniejszy papier fine art na świecie.',
    desc: 'Miękki, matowy papier bawełniany, na którym kolory są spokojne, a przejścia tonalne bardzo płynne. Nie odbija światła, więc dobrze wygląda w każdym oświetleniu i za szkłem. Uniwersalny wybór, gdy nie wiesz, od czego zacząć.',
    best: 'krajobraz, portret, reprodukcje, portfolio',
    about: 'Photo Rag 308 to jeden z najbardziej cenionych papierów fine art na świecie: 100% bawełna, matowa powierzchnia z delikatną, naturalną strukturą filcu i powłoka Premium Matt Inkjet. Lekka faktura rozprasza światło, więc wydruk nie ma refleksów i dobrze wygląda w galerii, za szkłem i w jasnym wnętrzu. Daje wierne kolory, głębokie, neutralne czernie, dużo szczegółów i płynne przejścia tonalne – sprawdza się w fotografii kolorowej i czarno-białej. Papier jest bezkwasowy, bez ligniny, buforowany węglanem wapnia, ma bardzo małą zawartość wybielaczy optycznych i spełnia normę muzealną ISO 9706. Wybierany do wystaw, portfolio, limitowanych edycji i reprodukcji obrazów i grafik.',
    spec: [['Skład', '100% bawełna'], ['Gramatura', '308 g/m²'], ['Grubość', '0,48 mm'], ['Powierzchnia', 'matowa, delikatna struktura filcu'], ['Powłoka', 'Premium Matt Inkjet'], ['Biel', '92,5% (ISO 11475, D65 2°)'], ['Nieprzezroczystość', '99%'], ['pH', '8,3 (DIN 53124)'], ['Bezkwasowy, bez ligniny', 'tak, buforowany węglanem wapnia'], ['Wybielacze optyczne (OBA)', 'bardzo niska zawartość'], ['Odporność na wodę', 'bardzo wysoka, schnie natychmiast'], ['Archiwalność', 'ISO 9706 – jakość muzealna']],
  },
  {
    slug: 'fine-art-william-turner', order: true, group: 'faktura', name: 'Hahnemühle William Turner', g: 310, base: '100% bawełna', surface: 'wyraźna faktura papieru akwarelowego', white: 'naturalna biel, bez wybielaczy', digi: true,
    lead: 'Faktura prawdziwego papieru akwarelowego.',
    desc: 'Czerpany na sicie papier z wyraźną, ręcznie wyczuwalną strukturą, nazwany na cześć angielskiego malarza. Naturalna, ciepła biel bez rozjaśniaczy optycznych sprawia, że wydruk wygląda jak praca na papierze, a nie jak zdjęcie.',
    best: 'reprodukcje akwareli i rysunku, nastrojowy krajobraz, grafika artystyczna',
    about: 'William Turner 310 to matowy papier ze 100% bawełny z wyraźną, wyczuwalną strukturą filcu, wzorowaną na tradycyjnym papierze akwarelowym. Faktura dodaje wydrukowi głębi i materialnego, artystycznego charakteru, a matowa powierzchnia nie daje odblasków. Papier jest biały, bez wybielaczy optycznych, bezkwasowy i bez ligniny – wygląd wydruku pozostaje stabilny latami. Najlepiej pasuje do reprodukcji malarstwa i grafiki, fotografii artystycznej, czarno-białej, pejzażu, portretu i wydruków giclée na wystawy i do limitowanych edycji. Przy zdjęciach z bardzo drobnymi detalami, które mają być idealnie gładkie, lepszy będzie papier o subtelniejszej strukturze (Photo Rag).',
    spec: [['Skład', '100% bawełna (Cotton Rag)'], ['Gramatura', '310 g/m²'], ['Grubość', '0,62 mm'], ['Powierzchnia', 'matowa, wyraźna struktura filcu (jak papier akwarelowy)'], ['Biel', '88,5% (ISO 11475, D65 2°)'], ['Nieprzezroczystość', '99% (ISO 2471)'], ['pH', '8,3 (DIN 53124)'], ['Bezkwasowy, bez ligniny', 'tak'], ['Wybielacze optyczne (OBA)', 'brak'], ['Schnięcie', 'szybkoschnący'], ['Tusze', 'pigmentowe i barwnikowe']],
  },
  {
    slug: 'fine-art-german-etching', order: true, stock: ['A4', 'A3'], group: 'faktura', name: 'Hahnemühle German Etching', g: 310, base: 'alfa-celuloza, czerpany na sicie', surface: 'aksamitna faktura papieru graficznego', white: 'ciepła biel', digi: true,
    lead: 'Papier graficzny o aksamitnej fakturze.',
    desc: 'Klasyczny papier do grafiki warsztatowej, przygotowany do druku pigmentowego. Ma delikatną, regularną strukturę i ciepły ton – nadaje pracom charakter odbitki graficznej. Dobra cena przy papierze o tak szlachetnym wyglądzie.',
    best: 'reprodukcje grafik i obrazów, ilustracja, czarno-biała fotografia artystyczna',
    about: 'German Etching to klasyczny papier „akwafortowy” o aksamitnie gładkiej powierzchni z delikatną strukturą – jeden z najpopularniejszych papierów fine art na świecie, polecany szczególnie do grafiki i fotografii. Jest w 100% celulozowy (alfa-celuloza), sztywny, bezkwasowy i spełnia wysokie standardy archiwalne. Daje ostrość, szeroki gamut barw i bogate przejścia tonalne, więc dobrze odwzorowuje zarówno reprodukcje obrazów i grafik, jak i fotografie. Powierzchnia jest wrażliwa na ścieranie – wydruk przechowujemy i wysyłamy w archiwalnej kopercie lub teczce.',
    spec: [['Skład', '100% alfa-celuloza'], ['Gramatura', '310 g/m²'], ['Grubość', '0,50 mm'], ['Powierzchnia', 'matowa, aksamitna, delikatna struktura'], ['Biel', '91,5% (ISO 11475, D65 2°)'], ['Nieprzezroczystość', '99% (ISO 2471)'], ['pH', '8,2 (DIN 53124)'], ['Bezkwasowy', 'tak'], ['Schnięcie', 'szybkoschnący'], ['Tusze', 'pigmentowe i wodne'], ['W pracowni', 'arkusze A3+ (wydruki A4 i A3 od ręki)']],
  },
  {
    slug: 'fine-art-imprime', group: 'mat', name: 'ImPrime Premium MC230 Matt Coated', g: 230, base: 'papier powlekany', surface: 'gładki mat', white: 'jasna biel', digi: false,
    lead: 'Matowy papier do plakatu, ilustracji i próbnych wydruków.',
    desc: 'Nie jest papierem bawełnianym, ale ma czystą biel, równą matową powierzchnię i dobrze trzyma kolor. Sprawdza się tam, gdzie liczy się cena: plakaty, ilustracje, prezentacje portfolio i próby kolorów przed drukiem na papierze muzealnym.',
    best: 'plakat, ilustracja, portfolio, wydruk próbny',
    roll: 'rola 44" (1118 mm) × 30 m – w pracowni',
    about: 'MC230 Matt Coated to matowy papier powlekany o wysokiej rozdzielczości (do 1440 dpi). Specjalna powłoka chłonie tusz, poprawia odwzorowanie kolorów i nie rozmazuje się podczas schnięcia – wydruk jest suchy i odporny na rozmazanie od razu po wyjściu z drukarki. Ma czystą, jasną biel, równą matową powierzchnię bez odblasków i dużą sztywność. Przeznaczony do użytku wewnątrz; można go laminować na zimno i na gorąco. Dobry wybór do plakatów, powiększeń zdjęć, ilustracji, prezentacji i wydruków próbnych przed drukiem na papierze bawełnianym.',
    spec: [['Rodzaj', 'papier powlekany, matowy (Matt Coated)'], ['Gramatura', '230 g/m²'], ['Grubość', '290 μm'], ['Rozdzielczość', 'do 1440 dpi'], ['Nieprzezroczystość', '98% ±2 (DIN 53146)'], ['Biel UV', '154% ±22 (ISO 11475) – zawiera rozjaśniacze optyczne'], ['Kolor L*a*b*', '97 / 4 / −14 (DIN 5033)'], ['Gładkość (Bekk)', '19 s ±10 (ISO 5627)'], ['pH', '7,3'], ['Sztywność md / cd', '89 / 46 mN (ISO 2493)'], ['Laminacja', 'na zimno i na gorąco'], ['Zastosowanie', 'wewnątrz · FSC Mix Credit']],
  },
];
// Media z roli spoza fine art (Artur 11.12: w pracowni role 44" ImPrime SM260, MC230, CB390 + Photo Rag Baryta).
export const ROLL = {
  sm260: {
    name: 'ImPrime Premium SM260 Bright White', short: 'satyna', roll: 'rola 44" (1118 mm) × 30 m',
    about: 'Uniwersalny papier fotograficzny o satynowym połysku (semi-gloss) i śnieżnobiałej powierzchni. Mikroporowa powłoka schnie niemal natychmiast i jest odporna na wodę, więc zdjęcia wychodzą prawie jak z laboratorium: żywe, prawdziwe kolory, dużo szczegółów i ostre krawędzie. Przy ekspozycji wewnątrz zwykle nie wymaga laminowania, a gdy trzeba – można go laminować na zimno i na gorąco. Do powiększeń zdjęć, plakatów, prezentacji i reprodukcji fotograficznych.',
    spec: [['Rodzaj', 'papier fotograficzny, mikroporowa powłoka'], ['Gramatura', '260 g/m²'], ['Grubość', '265 μm'], ['Powierzchnia', 'satyna (semi-gloss), połysk 50 ±5%'], ['Biel (R457)', '97 ±2%'], ['Kolor L*a*b*', '96,3 / 1,3 / −9,9'], ['Nieprzezroczystość', '96%'], ['Sztywność md / cd', '2,4 / 1,3 mN'], ['Trwałość na światło', '109 lat przy 500 lx × 10 h dziennie'], ['Laminacja', 'na zimno i na gorąco'], ['Schnięcie', 'szybkoschnący, odporny na wodę'], ['Zastosowanie', 'wewnątrz']],
  },
  mc230: null, // opis w PAPERS (fine-art-imprime)
  cb390: {
    name: 'ImPrime Premium CB390 Canvas Matt', short: 'płótno 390 g', roll: 'rola 44" (1118 mm) × 24 m',
    about: 'Matowe płótno z tkaniny poliestrowo-bawełnianej, powlekane jednostronnie pod druk atramentowy tuszami pigmentowymi i wodnymi. Naturalnie białe, bez wybielaczy optycznych, bezkwasowe, z miękką strukturą przypominającą len. Nadaje się na wystawy i reklamę, ale też na trwałe prace fotograficzne i reprodukcje dzieł sztuki. Bawełna w składzie sprawia, że faktura może się minimalnie różnić między partiami. Płótno naciągamy na drewniane krosno albo wysyłamy zwinięte w tubie, bez krosna.',
    spec: [['Materiał', 'tkanina poli/bawełna, powlekana jednostronnie'], ['Gramatura', '390 g/m²'], ['Powierzchnia', 'matowa, miękka struktura lnu'], ['Biel', 'naturalna, bez wybielaczy optycznych'], ['Kolor L*a*b*', '96,2 / 1,5 / −6,1'], ['Bezkwasowe', 'tak'], ['Tusze', 'pigmentowe i wodne'], ['Laminacja', 'nie'], ['Zastosowanie', 'wewnątrz']],
  },
};
export const GROUPS = [['mat', 'Matowe bawełniane'], ['faktura', 'Z fakturą – papiery artystyczne'], ['baryt', 'Barytowe – jak odbitka z ciemni']];
