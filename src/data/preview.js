// Podgląd na żywo: strefy w % szerokości/wysokości zdjęcia głównego.
// Kryształy K9 (5.12): podgląd zmienia się z wariantem – bez podstawki / na podstawce LED / serce fasetowane. Prostokąt 5×5×8 stoi PIONOWO (front 5×8 cm).
// vars: pierwszy pasujący fragment nazwy wariantu wybiera zdjęcie, strefę zdjęcia i miejsce napisu (wszystkie zdjęcia 16:9).
const KRT = (x, y, ph) => ({ x, y, size: 1.45, color: '#f4f1ea', blend: 'screen', font: 'serif', ph });
const TH = (pies) => [
  { re: 'podstawka LED', img: `img/f/krysztal-th-led${pies ? '-pies' : ''}.jpg`, label: 'Prostokąt + podstawka LED' },
  { re: 'Serce', img: 'img/f/krysztal-th-serce.jpg', label: 'Serce fasetowane 9,5×8 cm' },
  { re: 'kości', img: 'img/f/krysztal-th-kosc.jpg', label: 'Kość 12×7 cm' },
  { re: 'Prostokąt', img: `img/f/krysztal-th-prostokat${pies ? '-pies' : ''}.jpg`, label: 'Prostokąt 5×5×8 cm' },
];
// th: kafelki wariantów ze zdjęciem (każdy kupiony w xTool kształt osobno, podstawka LED jako osobny kafelek)
const KR = (ph, more = [], pies = false) => ({ th: TH(pies), img: 'img/f/krysztal-bez.jpg', ratio: '16/9', photo: { l: 42, t: 24, w: 18.5, h: 38 }, text: KRT(51.5, 70, ph),
  vars: [
    { re: 'podstawka LED', img: 'img/f/krysztal-led.jpg', photo: { l: 43, t: 20, w: 17.5, h: 37 }, tx: [52, 64] },
    { re: 'Serce', img: 'img/f/krysztal-serce.jpg', photo: { l: 37.5, t: 23, w: 25, h: 37 }, tx: [50, 67] },
    ...more,
  ] });
export const PREVIEW = {
  'krysztal-zdjecie': KR('Anna i Tomek · 2026'),
  'krysztal-slub': KR('Anna i Tomek · 14.06.2026'),
  'krysztal-pupil': KR('Max', [{ re: 'kości', img: 'img/f/krysztal-kosc.jpg', photo: { l: 25, t: 27, w: 25, h: 44 }, tx: [63, 47] }], true),
  'koperta-drewniana': { img: 'img/f/koperta-drewniana.jpg', ratio: '1408/768', text: { x: 31, y: 52, size: 4.2, color: '#6e4420', blend: 'multiply', font: 'script', ph: 'Ania' } },
  'bombka-akryl-zloty': { img: 'img/f/bombka-zlota.jpg', ratio: '1408/768', text: { x: 50.4, y: 60.6, size: 2.6, color: '#7a5a16', blend: 'multiply', font: 'script', ph: 'Zosia' } },
};
export const RECIPIENTS = [
  ['dla-niej', 'Dla niej', 'Prezenty personalizowane dla niej – biżuteria z grawerem, kryształy ze zdjęciem, akryle z piosenką i dekoracje z imieniem.', /naszyjnik|bransolet|krysztal-zdjecie|swieca|poduszka|akryl-piosenka|akryl-polaroid|zdjecie-na|lupek|etui-telefon|puzzle-akryl|litofania|szklo-ramka|kieliszki/],
  ['dla-niego', 'Dla niego', 'Prezenty z grawerem dla niego – karafki, szklanki do whisky, deski, breloki i nieśmiertelniki.', /kufel|whisky|karafka|deska|brelok-drewno|niesmiertelnik|tablica-rejestracyjna|etui-grawer|dlugopisy|kubek-termiczny|tumbler|skrzynka-wino/],
  ['dla-pary', 'Dla pary', 'Na rocznicę, walentynki i ślub – kryształy ze wspólnym zdjęciem, mapa nieba z dnia, w którym się poznaliście, i akryle z Waszą piosenką.', /krysztal-zdjecie|krysztal-slub|mapa-nieba|mapa-poznalismy|nasza-data|piosenka|kieliszki|puzzle-akryl|maz-zona|okladka-magazynu|akryl-bilet/],
  ['dla-dziecka', 'Dla dziecka', 'Prezenty z imieniem dziecka – inicjały na ścianę, bidony, książeczki, tablice do nauki pisania i zabawki 3D.', /inicjal|bidon|ksiazeczka|nauka-imienia|naklejki-scienne|lamibook|smok|kliker|puzzle-imie|brelok-3d|figurka|ruchomy|pchac/],
  ['dla-pupila', 'Dla pupila', 'Dla właścicieli psów i kotów – adresówki z grawerem, sylwetki z imieniem, portrety i kryształy ze zdjęciem pupila.', /pupil|psa|adresowka/],
];
const T = (x, y, size, o = {}) => ({ x, y, size, color: '#5a3a1c', blend: 'multiply', font: 'script', ...o });
Object.assign(PREVIEW, {
  // 10.12: dwie deski, które naprawdę kupujemy – buk 30×20 (Allegro) i bambus 32,5×25 z metalowym uchwytem (Action); ta sama kuchnia, skala 28,65 px/cm
  'deska-do-krojenia': { img: 'img/hf/deska-do-krojenia-1.jpg', ratio: '4/3', text: T(50.5, 50, 3.6, { ph: 'Kuchnia Babci Basi', color: '#4a2c12' }),
    vars: [{ re: 'Bambus', img: 'img/hf/deska-do-krojenia-bambus.jpg', tx: [50, 53] }, { re: 'Buk', img: 'img/hf/deska-do-krojenia-1.jpg', tx: [50.5, 50] }] },
  'numer-domu': { img: 'img/hf/numer-domu-1.jpg', ratio: '4/3', text: T(44.5, 55, 9, { ph: '24', color: '#1a1a1a', blend: 'normal', font: 'sans', weight: 700, shadow: 'none' }) },
  'niesmiertelnik': { img: 'img/hf/niesmiertelnik-1.jpg', ratio: '4/3', text: T(44, 47, 2.8, { ph: 'Tata', color: '#3c3c3c', font: 'serif', rotate: 22 }) },
  'naszyjnik-grawer': { img: 'img/hf/naszyjnik-grawer-1.jpg', ratio: '4/3', text: T(46.8, 58.5, 3.2, { ph: 'Zosia', color: '#6d5210' }) },
  'karafka-grawer': { img: 'img/hf/karafka-grawer-1.jpg', ratio: '4/3', text: T(50, 60, 5, { ph: 'AK', color: 'rgba(255,255,255,.8)', blend: 'normal', font: 'serif', shadow: '0 0 .2cqw rgba(0,0,0,.35)' }) },
  'szklanki-whisky': { img: 'img/hf/szklanki-whisky-1.jpg', ratio: '4/3', texts: [[34.5, 66], [65.5, 66]], text: T(0, 0, 2.8, { ph: 'Marek', color: 'rgba(255,255,255,.85)', blend: 'normal', shadow: '0 0 .2cqw rgba(0,0,0,.4)' }) },
  'sylwetka-psa': { img: 'img/hf/sylwetka-psa-1.jpg', ratio: '4/3', text: T(51.5, 76, 1.5, { ph: 'Luna', color: '#3b2410', font: 'serif' }) },
  'adresowka-psa': { img: 'img/hf/adresowka-psa-1.jpg', ratio: '4/3', text: T(64.2, 82, 1.5, { ph: 'Burek', color: '#3c3c3c', font: 'serif' }) },
  'tablica-wejscie-zarzadca': { img: 'img/hf/tablica-wejscie-zarzadca-1.jpg', ratio: '4/3', text: T(70, 46, 2.2, { ph: 'Wspólnota Mieszkaniowa', color: '#22262b', font: 'sans', weight: 600, blend: 'multiply', wrap: 14 }) },
  'termos-logo': { img: 'img/hf/termos-logo-1.jpg', ratio: '4/3', texts: [[35.5, 57], [50.5, 57], [66.3, 57]], text: T(0, 0, 1.2, { ph: 'TEAM', color: '#d9dde2', blend: 'screen', font: 'sans', weight: 700 }) },
  'mapa-nieba': { img: 'img/hf/mapa-nieba-1.jpg', ratio: '4/3', stars: { x: 50, y: 30.5, d: 15.8 }, text: T(50, 46, 1.0, { ph: 'Kraków · 14.06.2019', color: '#ffffff', blend: 'normal', font: 'serif' }) },
  'poduszka-zdjecie': { img: 'img/hf/poduszka-zdjecie-1.jpg', ratio: '4/3', photo: { l: 31, t: 33, w: 38, h: 50, blend: 'multiply', mask: false } },
  // 7.12: zdjęcie klienta na płótnie, filtr stylu (orientacyjny) nakłada [slug].astro – STYLE_FX
  // Obraz na płótnie (7.12): ta sama ściana, rozmiar płótna w skali (5,5 px/cm na 1024 px) – większy format = większy obraz nad komodą.
  'zdjecie-jako-obraz': { img: 'img/f/obraz-30x40.jpg', ratio: '4/3', photo: { l: 46.67, t: 24.78, w: 16.08, h: 28.67, blend: 'normal', mask: false },
    vars: [
      { re: '40×60', img: 'img/f/obraz-40x60.jpg', photo: { l: 43.92, t: 17.56, w: 21.5, h: 43 } },
      { re: '60×90', img: 'img/f/obraz-60x90.jpg', photo: { l: 38.58, t: 6.89, w: 32.25, h: 64.44 } },
      { re: '30×40', img: 'img/f/obraz-30x40.jpg', photo: { l: 46.67, t: 24.78, w: 16.08, h: 28.67 } },
    ] },
  'obraz-plotno': { img: 'img/hf/obraz-plotno-1.jpg', ratio: '4/3', photo: { l: 40, t: 8, w: 25, h: 38, blend: 'multiply', mask: false } },
});
