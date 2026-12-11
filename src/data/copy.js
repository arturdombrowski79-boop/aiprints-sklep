export const machineText = (m) => {
  const t = [];
  if (/UV 5|szkle/.test(m)) t.push(['Grawer laserowy we wnętrzu szkła', 'Laser xTool rysuje obraz punkt po punkcie w środku bryły. Grawer jest zamknięty w szkle – nie da się go zetrzeć ani zarysować.']);
  if (/MOPA/.test(m)) t.push(['Laser MOPA', 'Znakujemy stal i aluminium laserem MOPA. Grawer jest ciemny albo kolorowy, trwały i odporny na ścieranie.']);
  if (/CO₂|CO2/.test(m)) t.push(['Laser CO₂', 'Grawer jest wypalony w drewnie, skórze albo akrylu. Nie odpada i nie blaknie jak nadruk.']);
  if (/GoArt|UV A3/.test(m)) t.push(['Druk UV', 'Drukujemy na drukarce UV z białym poddrukiem i lakierem. Kolory są żywe, a nadruk odporny na wodę i zarysowania.']);
  if (/Latex/.test(m)) t.push(['HP Latex + ploter Summa', 'Druk wielkoformatowy farbami lateksowymi – bez zapachu, odporny na słońce i deszcz. Docinamy na ploterze Summa S3.']);
  if (/Bambu/.test(m)) t.push(['Druk 3D', 'Drukujemy na drukarkach Bambu Lab, także w kilku kolorach naraz. Każdy wydruk sprawdzamy i wykańczamy ręcznie.']);
  if (/Sony a7R/.test(m)) t.push(['Fotografia reprodukcyjna Sony a7R V', 'Obraz fotografujemy aparatem 61 Mpx z obiektywem makro na statywie, ustawionym idealnie równolegle do płótna. Dwie lampy pod kątem 45° z filtrami polaryzacyjnymi (polaryzacja krzyżowa) gaszą odblaski farby i werniksu, a wzornik kolorów w kadrze pozwala odtworzyć barwy obiektywnie, a nie „na oko”.'], ['Kalibracja na EIZO', 'Plik wywołujemy z RAW na skalibrowanym monitorze EIZO z profilem aparatu zbudowanym na wzorniku. Kolory porównujemy z oryginałem obok monitora, w świetle dziennym 5000 K.']);
  if (/D1000/.test(m)) t.push(['Laboratorium Epson SureLab D1000', 'Suchy minilab (DryLab) z 6 tuszami Epson UltraChrome, 1440×720 dpi i kroplą od 2,5 pl. Bez chemii, z profilem ICC dla każdego papieru – kolory jak z laboratorium, nie z automatu.']);
  if (/Epson|P9500|D1000|F500/.test(m)) t.push(['Druk fotograficzny Epson', 'Profesjonalne drukarki fotograficzne i monitor Eizo z kalibracją – kolor na wydruku zgadza się z tym, co widzisz w projekcie.']);
  if (/Xerox/.test(m)) t.push(['Druk cyfrowy Xerox', 'Druk na papierach do 350 g z wykończeniem: bigowanie, zszywanie, broszurowanie.']);
  if (/Mac Studio|farma AI/.test(m)) t.push(['Montaż na Macu Studio', 'Wybieramy najlepsze ujęcia, wyrównujemy kolory i jasność, dodajemy muzykę, napisy i mapę trasy z GPS. Lektor to sztuczny głos (AI) czytający przygotowany przez nas tekst.'], ['Gotowy film linkiem', 'Nic nie wysyłamy pocztą – film w MP4 (do 4K) dostajesz linkiem do pobrania w mailu. Poprawki po obejrzeniu są w cenie.']);
  if (!t.length) t.push(['Pracownia AiPrints.pl', 'Projekt, produkcja i pakowanie w naszej pracowni w Chorzowie.']);
  return t;
};
export const B2B = ['dla-firm', 'wspolnoty-i-spoldzielnie', 'salony-beauty', 'druk-wielkoformatowy', 'szkoly-i-przedszkola'];
// Dłuższe opisy wybranych produktów (akapity między nazwą a informacją o realizacji).
const EXTRA = {
  'odbitki-drylab': [
    'Odbitki Fine Print to zdjęcia drukowane tak, jak w laboratorium fotograficznym, a nie w automacie przy kasie. Drukujemy je na suchym laboratorium Epson SureLab D1000 (DryLab), a każde zdjęcie przed drukiem ogląda człowiek na skalibrowanym monitorze EIZO.',
    '## Czym różnią się od odbitek z marketu',
    'Automat w markecie drukuje to, co dostanie: bez korekty, z domyślnym profilem i zwykle na trzech barwnikach. U nas laboratorium ma 6 tuszy – oprócz cyjanu, magenty, żółtego i czarnego także jasny cyjan i jasną magentę – i drukuje w rozdzielczości 1440×720 dpi kroplą od 2,5 pikolitra. Dzięki temu przejścia na niebie i skórze są gładkie, bez schodków, a cienie mają rysunek zamiast czarnej plamy. Każdy plik dostaje profil ICC konkretnego papieru, więc odbitka wygląda tak samo dziś i przy dodruku za rok.',
    '## Szeroka gama barw i pliki w Adobe RGB',
    'Fotografujesz w Adobe RGB? Nie musisz konwertować zdjęć do sRGB. Pliki w Adobe RGB, sRGB i Display P3 (zdjęcia z iPhone’a) drukujemy z ich własnym profilem i przeliczamy prosto na profil papieru. Szeroka gama barw laboratorium Epson oddaje turkusy morza, soczyste zielenie i nasycone czerwienie, które w automacie wychodzą płasko i szaro.',
    '## Papier fotograficzny Epson',
    'Do wyboru błyszczący Epson – żywe kolory i głęboka czerń, do albumu i ramki – albo matowy, bez odblasków i odcisków palców, dobry za szybą i w jasnym pokoju. Cena jest ta sama. Formaty 10×15, 13×18, 15×21 i 20×30 cm.',
    '## Co sprawdzamy przed drukiem',
    'Kadr do formatu (nic ważnego nie zostanie ucięte – jeśli zdjęcie ma inne proporcje, zapytamy o kadr albo zostawimy biały margines), rozdzielczość, ekspozycję i balans bieli. Korekty robimy tylko, gdy prosisz albo gdy zdjęcie jest wyraźnie za ciemne – fotografom drukujemy bez zmian, dokładnie z pliku. Możesz wgrać nawet kilkaset zdjęć; zwykle są gotowe w 24 h.',
    '## Większy format albo inny papier',
    'Powiększenia od 30×40 do 70×100 cm drukujemy pigmentowo na Epson SureColor P9500 na papierach ImPrime z roli – satynowym SM260 Bright White albo matowym MC230 Matt Coated. Na wystawę, do sprzedaży albo na prezent – wydruki fine art na bawełnianych papierach Hahnemühle z opcjonalnym certyfikatem Digigraphie®, a także zdjęcia na płótnie. Wszystkie znajdziesz niżej na tej stronie.',
  ],
  'reprodukcja-obrazu': [
    'Obraz to nie plik. Ma fakturę pędzla, werniks, który łapie światło, i kolory, które rano wyglądają trochę inaczej niż wieczorem. Dobra reprodukcja nie ma go „ładnie sfotografować” – ma go wiernie przenieść na papier albo płótno: z tą samą głębią czerni, tym samym ciepłem ochry i fakturą, którą widać z bliska. Tak do tego podchodzimy w naszej pracowni w Chorzowie.',
    'Robimy to dla artystów, którzy chcą sprzedawać wydruki swoich prac w limitowanych edycjach, i dla rodzin – kiedy obraz babci ma trafić do każdego z wnuków, a oryginał spokojnie zostać w domu.',
    '## 1. Rozmowa przy obrazie',
    'Przynosisz obraz do pracowni (ul. Okrężna 98B – najlepiej po telefonie 609 040 274). Oglądamy go razem: technikę, werniks, fakturę, złocenia. Pytamy, do czego ma służyć reprodukcja – edycja na sprzedaż, prezent, katalog czy Instagram – bo od tego zależy papier i rozmiar wydruku. Jeśli wolisz, fotografujemy przy Tobie i od razu oddajemy obraz; zwykle zostaje u nas jeden dzień roboczy.',
    '## 2. Światło, które nie kłamie',
    'Obraz ustawiamy płasko i pionowo, a aparat Sony a7R V (61 Mpx) z obiektywem makro – na statywie, dokładnie w osi jego środka, żeby nie zniekształcić proporcji. Po bokach stają dwie lampy studyjne z softboxami, pod kątem 45°. Na lampach są folie polaryzacyjne, na obiektywie filtr polaryzacyjny – to polaryzacja krzyżowa. Dzięki niej znikają błyski werniksu, a grudki farby przestają świecić jak lusterka. Zostaje czysty kolor i faktura, którą widać, gdy patrzysz na obraz z boku.',
    '## 3. Kolor mierzony, nie zgadywany',
    'W pierwszym kadrze obok obrazu stawiamy wzornik kolorów o znanych wartościach. Z niego budujemy profil barwny dla tego światła i tego aparatu – dlatego czerwień kadmowa zostaje czerwienią kadmową, a nie „ładniejszą” czerwienią z telefonu. Fotografujemy w RAW. Obrazy z grubą fakturą (impasto) dodatkowo w trybie Pixel Shift: aparat składa jedno zdjęcie z kilkunastu ekspozycji przesuniętych o ułamek piksela, więc widać każde pociągnięcie pędzla.',
    '## 4. Wywołanie obok oryginału',
    'Plik opracowujemy na skalibrowanym monitorze EIZO. Prostujemy krawędzie, wyrównujemy światło na całej powierzchni i – co najważniejsze – porównujemy ekran z oryginałem, który stoi obok w świetle o barwie dnia (5000 K). Niczego nie upiększamy: nie podbijamy nasycenia, nie wygładzamy płótna. Reprodukcja ma być wierna, nie efektowna.',
    '## 5. Wydruk próbny i dobór papieru',
    'Zanim powstanie właściwy wydruk, drukujemy próbę i oglądamy ją przy obrazie. Drukujemy pigmentowo (giclée) na Epson SureColor P9500 – 12 tuszy, płynne przejścia tonalne i trwałość liczona w dziesięcioleciach, nie w latach. Materiał dobieramy do pracy: do olejów i akryli płótno naciągnięte na krosno, które z odległości trudno odróżnić od oryginału, albo matowy papier ImPrime – głęboka czerń, spokojna, aksamitna powierzchnia bez odblasków. Do akwareli, grafik i rysunków – bawełniane papiery Hahnemühle: William Turner z fakturą papieru akwarelowego albo German Etching z delikatną fakturą filcu. Wszystkie bezkwasowe, archiwalne.',
    '## 6. Odbiór, pliki i archiwum',
    'Wydruk odbierasz razem z obrazem albo wysyłamy go Paczkomatem lub kurierem (płótna kurierem), zabezpieczony w tubie lub kartonie. Pliki dostajesz linkiem: MASTER TIFF 16 bit w pełnej rozdzielczości – wystarczy na wydruk większy niż oryginał – oraz JPG do internetu. Zostają też w naszym archiwum, więc po kolejne egzemplarze nie trzeba już przynosić obrazu. Na życzenie przygotujemy limitowaną, numerowaną edycję z certyfikatem Digigraphie® by Epson, podpisaną przez autora.',
    '## Jak zamówić',
    'Wybierz wariant według dłuższego boku obrazu (bez ramy) i opłać zamówienie – albo zadzwoń, umówimy termin i zapłacisz na miejscu. Obrazów za szybą najlepiej nie oprawiać na czas zdjęć (szkło daje odblaski); otwartą ramę zwykle zostawiamy. Prace większe niż 120 cm i nietypowe (złocenia, lustra, rzeźba) wyceniamy indywidualnie. Prawa autorskie zostają przy autorze: reprodukujemy prace własne klienta albo za zgodą autora lub spadkobierców (prace autorów zmarłych ponad 70 lat temu są w domenie publicznej).',
  ],
  'oznakowanie-gabinetu': [
    'Podstawowe oznakowanie gabinetu kosmetycznego i gabinetu z laserem: zakaz palenia tytoniu i e-papierosów (przy wejściu lub recepcji, 15×20 cm), apteczka pierwszej pomocy (nad apteczką, 15×15 cm), instrukcja udzielania pierwszej pomocy z numerami 112 i 999 oraz listą osób przeszkolonych (przy apteczce, A4), ostrzeżenie o promieniowaniu laserowym (na drzwiach gabinetu, A4), nakaz stosowania okularów ochronnych (drzwi i stanowisko lasera, 10×10 cm) i etykiety odpadów medycznych na pojemniki i worki (ok. 10×15 cm). Tabliczki wykonujemy na PCV 1 mm albo na plexi 3 mm z nadrukiem UV.',
    'Na tablicy przy laserze umieszczamy tekst: „UWAGA! PROMIENIOWANIE LASEROWE. Wstęp podczas wykonywania zabiegu wyłącznie dla osób upoważnionych. Obowiązek stosowania odpowiednio dobranych okularów ochronnych.” oraz klasę lasera i długość fali – przepisujemy je dokładnie z instrukcji lub tabliczki znamionowej Twojego urządzenia (prześlij jej zdjęcie), nigdy z domysłu. To, czy trzeba wyznaczyć i oznakować strefę laserową, zależy od oceny ryzyka w gabinecie.',
  ],
  'pieczatki-firmowe': [
    'Pieczątki dla firm, gabinetów, szkół i wspólnot: firmowe z nazwą, adresem i NIP, imienne (lekarz, kosmetolog, nauczyciel), okrągłe, kieszonkowe i datowniki. Gumkę grawerujemy laserem w naszej pracowni, więc tekst i logo są ostre nawet przy małych literach.',
    'Wpisz treść pieczątki (linia po linii) albo prześlij logo – przed wykonaniem wyślemy projekt odcisku do akceptacji. Kolor tuszu do wyboru: niebieski, czarny, czerwony, zielony, fioletowy. Zużytą gumkę w Twojej obudowie wymienimy na nową.',
  ],
  'oznakowanie-higieniczne-gabinetu': [
    'Na każde stanowisko zabiegowe – tabliczka A5 „BEZPIECZEŃSTWO I HIGIENA: Narzędzia, sprzęt, przybory i akcesoria używane podczas zabiegu są czyste, zdezynfekowane, a jeżeli jest to wymagane – wysterylizowane. Pakiety sterylne otwieramy bezpośrednio przed zabiegiem w obecności klienta.” Taką informację przy stanowisku pracy wskazują aktualne zalecenia GIS dla gabinetów.',
    'W komplecie także: instrukcja higienicznego mycia rąk (A4 nad umywalką) i higienicznej dezynfekcji rąk (A4 przy dozowniku); oznaczenia stref: brudna – narzędzia użyte, czysta – narzędzia umyte i zdezynfekowane, sterylna – pakiety po sterylizacji; tabliczki: pakiety sterylne – przechowywać w suchym i zamkniętym miejscu, narzędzia jednorazowe, bielizna czysta, bielizna brudna, środki czystości i preparaty chemiczne – dostęp tylko dla personelu; tabliczki na drzwi: pomieszczenie gospodarcze, zaplecze personelu, WC.',
    'Dwie wersje: PCV 1 mm z nadrukiem (ekonomiczna, lekka, zmywalna) albo plexi 3 mm z nadrukiem UV na dystansach lub taśmie (elegancka, do recepcji i gabinetów). Wszystko w jednym stylu z logo i kolorami salonu. Liczbę stanowisk podaj w uwagach – tabliczkę A5 dostaje każde stanowisko. Wymagania sanepidu mogą się różnić – przed zamówieniem warto potwierdzić listę z inspektorem.',
  ],
};
export function describe(p, catName) {
  const b2b = B2B.includes(p.cat);
  const a = `${p.name}${p.variants ? ' – ' + p.variants.charAt(0).toLowerCase() + p.variants.slice(1) : ''}.`;
  const b = p.repro
    ? 'Realizacja: fotografia i pliki zwykle w 1–3 dni robocze od dostarczenia obrazu, wydruk 2–5 dni roboczych. Gotowy wydruk odbierasz razem z obrazem w pracowni albo wysyłamy go Paczkomatem lub kurierem (płótna – kurierem).'
    : p.kind === 'files'
    ? `Drukujemy z Twoich plików: wybierasz je tutaj (do 2 GB na plik), wgrywasz po zakupie z linku w mailu albo podajesz link do Dysku Google czy WeTransfer.${p.many ? ' Potrzebne: ' + p.many + '.' : ''} Przed drukiem sprawdzamy każdy plik – rozdzielczość, spady, kolory i kadr. Jeśli coś trzeba poprawić albo plik trzeba przyciąć do wymiaru, przed produkcją wyślemy Ci podgląd do akceptacji; gdy plik jest gotowy do druku, od razu drukujemy. Realizacja zwykle 2–7 dni roboczych.`
    : p.kind === 'ready'
    ? 'Gotowy produkt z naszej pracowni – wysyłamy zwykle w 1–3 dni robocze. Bez personalizacji możesz go zwrócić w ciągu 14 dni.'
    : b2b
    ? 'Przygotujemy projekt według Twoich danych i logo, a przed produkcją wyślemy go do akceptacji. Przy kolejnych zamówieniach korzystamy z tego samego szablonu, więc nie płacisz drugi raz za projekt. Wystawiamy fakturę VAT.'
    : 'Po zamówieniu przygotujemy projekt i wyślemy go do akceptacji na e-mail. Produkcję zaczynamy dopiero, gdy go zatwierdzisz – poprawki przed akceptacją są bezpłatne. Wykonanie trwa zwykle 5–10 dni roboczych od akceptacji.';
  return [a, ...(EXTRA[p.slug] || []), b];
}
export const optionsOf = (p) => {
  if (p.tiers) return { label: p.tiers.every((t) => /^[SML]$/.test(t.k)) ? 'Rozmiar' : 'Wariant', opts: p.tiers.map((t) => ({ k: t.k, p: t.p })) };
  const seg = (p.variants || '').split(',').map((s) => s.trim()).find((s) => s.includes('/') && s.length < 48);
  if (!seg) return null;
  return { label: 'Wariant', opts: seg.split('/').map((s) => ({ k: s.trim(), p: null })).filter((o) => o.k) };
};
export const qtyTiers = (t) => [...(t || '').matchAll(/(\d+)\+\s*(\d+)/g)].map((m) => ({ q: +m[1], p: +m[2] }));

// produkty liczone za m² (fototapety, banery, folie): klient podaje wymiary w cm
export const isM2 = (p) => /zł\s*\/\s*m²/.test(p.priceText || '');
