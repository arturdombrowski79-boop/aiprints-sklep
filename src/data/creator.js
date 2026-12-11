// Konfiguracja kreatora produktów.
// area: pole nadruku w % obrazu makiety (x, y, w, h); mm: fizyczny wymiar pola (szer., wys.)
// mode: print = pełny kolor (UV / DTF / sublimacja), laser = grawer (jeden kolor), frost = grawer w szkle
const GARMENT = [
  ['Biały', '#ffffff'], ['Czarny', '#1d1d1f'], ['Granatowy', '#1f2a44'], ['Szary melanż', '#9a9da1'], ['Czerwony', '#c8102e'],
  ['Butelkowa zieleń', '#1f4d3a'], ['Pudrowy róż', '#e8b4b8'], ['Błękitny', '#8ec5e8'], ['Żółty', '#f6c945'],
];
const TUMBLER = [['Biały', '#ffffff'], ['Czarny', '#232325'], ['Granatowy', '#24324f'], ['Miętowy', '#a8dcc8'], ['Różowy', '#f2b8c6'], ['Grafitowy', '#55585c']];
// 9.12: grawer laserowy na kubkach – tylko kolory, które mamy albo kupujemy w xTool (tumbler 20 oz). Różowego/miętowego/białego nie ma skąd wziąć.
const TUMBLER_LASER = [['Ceglasty', '#9a4b3d'], ['Czarny', '#232325'], ['Granatowy', '#24324f']];
const TUMBLER_NOTE = 'Ceglasty mamy od ręki. Czarny i granatowy zamawiamy w xTool – mieszczą się w terminie realizacji.';
const PLATE = [['Biały akryl', '#ffffff'], ['Czarny akryl', '#151515'], ['Złote lustro', '#d4ab45'], ['Srebrne lustro', '#c3c7cc'], ['Grafit', '#4a4d52']];
const CASE = [['Biały', '#ffffff'], ['Czarny', '#1d1d1f'], ['Pudrowy róż', '#e8b4b8'], ['Miętowy', '#a8dcc8'], ['Lawendowy', '#c9b8e6'], ['Granatowy', '#24324f']];
// 9.12 (audyt): na czarnym kubku sublimacja nie wyjdzie – bez czarnego. Kolorowe = białe z zewnątrz, kolorowe wnętrze i ucho (ECO FUNNY, Allegro/Agawa, dostawa 1 dzień); biały i czerwony mamy.
const MUG = [['Biały', '#ffffff'], ['Czerwony', '#c8102e'], ['Różowy', '#f2b8c6'], ['Niebieski', '#3d7fc4'], ['Granatowy', '#24324f'], ['Zielony', '#6dbb5a']];
const MUG_NOTE = 'Kubek jest biały z zewnątrz – kolor ma wnętrze i ucho. Biały i czerwony mamy od ręki, pozostałe kupujemy pod Twoje zamówienie (mieści się w terminie).';
const GARMENT_NOTE = 'Koszulkę lub bluzę w wybranym kolorze i rozmiarze kupujemy pod Twoje zamówienie – mieści się w terminie realizacji.';
const CASE_NOTE = 'Etui pod Twój model telefonu kupujemy pod zamówienie – dostępne kolory zależą od modelu, potwierdzimy przy projekcie.';

const tee = { mock: true, colors: GARMENT, colorNote: GARMENT_NOTE, sizes: ['S', 'M', 'L', 'XL', 'XXL', '3XL'], mode: 'print',
  sides: [{ id: 'front', name: 'Przód', img: 'img/mk/koszulka-przod.webp', area: [32, 24, 36, 46], mm: [280, 360] },
          { id: 'back', name: 'Tył', img: 'img/mk/koszulka-tyl.webp', area: [31, 18, 38, 50], mm: [300, 400], extra: 20 }] };
const hoodie = { mock: true, colors: GARMENT, colorNote: GARMENT_NOTE, sizes: ['S', 'M', 'L', 'XL', 'XXL', '3XL'], mode: 'print',
  sides: [{ id: 'front', name: 'Przód', img: 'img/mk/bluza-przod.webp', area: [35, 29, 30, 25], mm: [250, 210] },
          { id: 'back', name: 'Tył', img: 'img/mk/bluza-tyl.webp', area: [32, 30, 36, 42], mm: [300, 350], extra: 25 }] };
const tumbler = (mode) => ({ mock: true, colors: mode === 'laser' ? TUMBLER_LASER : TUMBLER, colorNote: mode === 'laser' ? TUMBLER_NOTE : 'Kubek termiczny w wybranym kolorze kupujemy pod Twoje zamówienie – mieści się w terminie realizacji.', mode, ink: mode === 'laser' ? '#cfd3d7' : null,
  sides: [{ id: 'front', name: 'Przód', img: 'img/mk/tumbler.webp', area: [35, 24, 30, 54], mm: [70, 130] }] });
const plate = { mock: true, colors: PLATE, mode: 'print', bg: 'linear-gradient(180deg,#e9eaeb,#d9dadc)',
  sides: [{ id: 'front', name: 'Tabliczka', img: 'img/mk/tabliczka.webp', area: [12, 24, 76, 52], mm: [300, 200] }] };
const round = { mock: true, colors: PLATE, mode: 'print', bg: 'linear-gradient(180deg,#e9eaeb,#d9dadc)',
  sides: [{ id: 'front', name: 'Szyld', img: 'img/mk/szyld-okragly.webp', area: [14, 14, 72, 72], mm: [500, 500], clip: 'circle' }] };

const BG = 'linear-gradient(180deg,#eef0f1,#dfe2e4)';
const STEEL = '#3d4043', WOOD = '#4a2a12';
const one = (img, area, mm, o = {}) => ({ bg: BG, mask: true, ...o, sides: [{ id: 'front', name: o.name || 'Przód', img: 'img/mk/' + img + '.webp', area, mm, ...(o.clip ? { clip: o.clip } : {}) }] });

export const CREATOR = {
  'koszulka-z-nadrukiem': { ...tee, colors: [['Biały', '#ffffff']], colorNote: null }, // 28.11: sublimacja – tylko biała poliestrowa, nadruk do 40×60 cm
  'bluza-z-nadrukiem': hoodie,
  // 28.11: odzież z folii flex i sublimacja – kreator do własnego projektu (flex = jeden kolor folii; projekt i tak idzie do akceptacji)
  'koszulka-firmowa-flex': tee, 'koszulka-logo-imie-flex': tee, 'bluza-firmowa-flex': hoodie, 'koszulka-sportowa-sublimacja': tee,
  'kubek-z-nadrukiem': { mock: true, colors: MUG, colorNote: MUG_NOTE, mode: 'print', sides: [{ id: 'front', name: 'Przód', img: 'img/mk/kubek.webp', area: [13, 28, 46, 42], mm: [90, 80] }] },
  'tumbler-uv-kolor': tumbler('print'),
  // 9.12: termos = butelka 500 ml (jak na zdjęciach), nie tumbler; matowe butelki bez nadruku kupujemy na Allegro w wybranym kolorze
  'termos-logo': one('bidon', [37, 32, 25.6, 52], [70, 142], { mock: true, colors: TUMBLER, mode: 'laser', ink: '#cfd3d7', name: 'Termos',
    colorNote: 'Matową butelkę w wybranym kolorze kupujemy pod Twoje zamówienie – mieści się w terminie realizacji.' }),
  'kubek-termiczny-grawer': tumbler('laser'),
  'tabliczka-drzwi': plate, 'tabliczka-logo-salon': plate, 'tabliczka-adres-dystanse': plate, 'tabliczka-scienna-qr': plate, 'tabliczki-pomieszczenia': plate,
  'szyld-okragly-logo': round, 'szyld-okragly-led': round,
  // etui, foto, drewno, stal (makiety bez tła, projekt przycinany do kształtu produktu)
  'etui-telefon-uv': one('etui-bialy', [29.8, 8, 40.5, 84], [75, 156], { mock: true, colors: CASE, colorNote: CASE_NOTE, mode: 'print', name: 'Tył etui' }),
  'etui-grawer': one('etui-drewno', [28.7, 8, 42.6, 84], [76, 150], { mode: 'laser', ink: WOOD, name: 'Tył etui' }),
  'bidon-dziecko-uv': one('bidon', [37, 32, 25.6, 52], [70, 142], { mock: true, colors: TUMBLER, mode: 'print', name: 'Bidon' }),
  'tabliczka-wc-kwadrat': { ...one('tabliczka-kw', [14, 14, 72, 72], [150, 150], { mock: true, colors: PLATE, mode: 'print', name: 'Tabliczka' }) },
  'tabliczka-przedszkole': plate,
  'poduszka-zdjecie': one('poduszka', [14, 14, 72, 72], [380, 380], { mode: 'print', blend: 'multiply', name: 'Poszewka' }),
  'obraz-plotno': one('plotno', [19, 11.7, 53.6, 71.5], [300, 400], { mode: 'print', blend: 'multiply', name: 'Płótno' }),
  'fotopanel-aluminium': one('fotopanel', [8, 20.6, 84, 58.8], [300, 210], { mode: 'print', name: 'Fotopanel' }),
  'puzzle-zdjecie': one('puzzle', [8, 18.4, 84, 63.1], [280, 210], { mode: 'print', blend: 'multiply', name: 'Puzzle' }),
  'zdjecie-na-drewnie': one('sklejka', [8, 17.6, 84, 64.8], [300, 231], { mode: 'print', blend: 'multiply', name: 'Deska' }),
  'lupek-zdjecie': one('lupek', [12, 25, 76, 50], [300, 197], { mode: 'print', defColor: '#ffffff', name: 'Łupek' }),
  'podkladki-zestaw': one('podkladka', [12, 12, 76, 76], [95, 95], { mode: 'laser', ink: WOOD, clip: 'circle', name: 'Podkładka' }),
  'pudelko-grawer': one('pudelko', [12, 21, 76, 58], [250, 190], { mode: 'laser', ink: WOOD, name: 'Wieczko' }),
  'brelok-drewno-skora': one('brelok-drewno', [47, 40, 41, 17.5], [56, 24], { mode: 'laser', ink: WOOD, zoom: 1.5, name: 'Brelok' }),
  'adresowka-psa': one('adresowka', [22, 40, 56, 34], [33, 20], { mode: 'laser', ink: STEEL, name: 'Adresówka' }),
  'niesmiertelnik': one('niesmiertelnik', [37, 45, 25, 41], [26, 43], { mode: 'laser', ink: STEEL, zoom: 1.6, name: 'Blaszka' }),
  'bransoletka-stal': one('bransoletka', [18, 45.5, 68, 9], [48, 6.4], { mode: 'laser', ink: STEEL, zoom: 1.4, name: 'Blaszka' }),
  // produkty na prawdziwych zdjęciach (bez zmiany koloru)
  'deska-do-krojenia': { mode: 'laser', ink: '#4a2a12', sides: [{ id: 'front', name: 'Deska', img: 'img/hf/deska-do-krojenia-1.jpg', area: [36, 30, 28, 42], mm: [180, 200] }] },
  'naszyjnik-grawer': { mode: 'laser', ink: '#4b3510', zoom: 3.2, sides: [{ id: 'front', name: 'Zawieszka', img: 'img/hf/naszyjnik-grawer-1.jpg', area: [59, 49.5, 11, 14.5], mm: [20, 20], clip: 'circle' }] },
  'karafka-grawer': { mode: 'frost', zoom: 2.2, sides: [{ id: 'front', name: 'Karafka', img: 'img/hf/karafka-grawer-1.jpg', area: [44, 58, 14, 18], mm: [70, 68] }] },
  // 28.11: lampka LED – pleksi 5 mm na podstawce, grawer od tyłu świeci ciepło (tryb frost + ciepły kolor); pole 124×164 mm na płycie 140×190
  'lampka-led-grawer': { mode: 'frost', ink: '#ffd9a3', what: 'grawer na pleksi – świeci ciepłym światłem', sides: [{ id: 'front', name: 'Pleksi', img: 'img/mk/lampka-led.webp', area: [37.1, 16.7, 28.3, 50], mm: [124, 164] }] },
  'numer-domu': { mode: 'print', defColor: '#1a1a1a', sides: [{ id: 'front', name: 'Tabliczka', img: 'img/hf/numer-domu-1.jpg', area: [26, 35, 31, 27], mm: [300, 195] }] },
};

// nowe produkty z kreatorem (dokładane do katalogu)
export const CREATOR_PRODUCTS = [
  { slug: 'koszulka-z-nadrukiem', name: 'Koszulka z własnym nadrukiem', price: 69, variants: 'biała, S–3XL, nadruk przód i tył', sub: 'Odzież i kubki' },
  { slug: 'bluza-z-nadrukiem', name: 'Bluza z kapturem z własnym nadrukiem', price: 149, variants: '9 kolorów, S–3XL, przód i tył', sub: 'Odzież i kubki' },
  { slug: 'kubek-z-nadrukiem', name: 'Kubek ceramiczny z nadrukiem', price: 45, variants: '330 ml, 6 kolorów, zdjęcie lub logo', sub: 'Odzież i kubki' },
];
