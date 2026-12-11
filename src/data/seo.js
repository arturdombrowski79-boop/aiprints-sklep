// SEO tytułów i opisów (7.12, audyt on-page – tools/seo_audit.py).
// Tytuł produktu: [fraza klienta] – [cena] | AiPrints.pl, maks. ~62 znaki (seoTitle). Nazwa produktu (H1, koszyk) bez zmian –
// tu tylko nazwa „pod wyszukiwarkę”, gdy klient szuka inaczej niż brzmi nazwa w sklepie. Wyłącznie prawdziwe informacje.
// Frazy z Search Console (wyświetlenia, 7.12): obraz ze zdjęcia na płótnie, odblaski z logo, breloczki z grawerem, wizytówki z lakierem uv 3d,
// fartuch z nadrukiem, bluza z własnym nadrukiem, płyty pcv z nadrukiem, druk na dibondzie, wydruki fine art, przypinki, litofania,
// zawieszki zapachowe z nadrukiem, klepsydra, personalizowany bidon, pieczątka firmowa cena, druk na plexi, fototapeta na wymiar cena,
// kryształ 3d ze zdjęciem, zdjęcia na magnesach, etykiety na butelki.
export const PROD_T = {
  'obraz-plotno': 'Obraz ze zdjęcia na płótnie',
  'brelok-drewno-skora': 'Breloczki z grawerem imienia – drewno lub skóra',
  'wizytowki-lakier-3d': 'Wizytówki z lakierem UV 3D (wypukłym)',
  'fartuch-firmowy-flex': 'Fartuch z nadrukiem logo i imienia',
  'bluza-firmowa-flex': 'Bluza z własnym nadrukiem logo',
  'koszulka-firmowa-flex': 'Koszulka firmowa z nadrukiem logo',
  'koszulka-logo-imie-flex': 'Koszulki dla zespołu z logo i imieniem',
  'koszulka-z-nadrukiem': 'Koszulka z własnym nadrukiem ze zdjęciem',
  'kubek-z-nadrukiem': 'Kubek z nadrukiem – zdjęcie, logo, napis',
  'tablica-pcv-dibond': 'Płyty PCV i Dibond z nadrukiem',
  'druk-uv-na-plycie': 'Druk na plexi, PCV i Dibondzie (UV)',
  'fine-art-druk': 'Wydruki fine art i Digigraphie® (giclée)',
  'przypinki-buttony': 'Przypinki z własnym projektem (buttony)',
  'litofania-lampka': 'Litofania – lampka 3D ze zdjęciem',
  'zawieszka-zapachowa-auto': 'Zawieszki zapachowe z nadrukiem do auta',
  'klepsydry': 'Klepsydry – druk nekrologów',
  'bidon-dziecko-uv': 'Personalizowany bidon dla dziecka z imieniem',
  'pieczatki-firmowe': 'Pieczątka firmowa, imienna lub okrągła',
  'magnesy-zdjecia': 'Zdjęcia na magnesach – 9 magnesów',
  'butelka-personalizacja': 'Etykiety na butelki (druk UV) lub grawer',
  'odbitki-drylab': 'Odbitki zdjęć 10×15, 13×18, 15×21, 20×30',
  'druk-cyfrowy-arkusz': 'Ksero i druk cyfrowy A4, A3, SRA3',
  'plakat-wielkoformatowy': 'Plakaty wielkoformatowe A2–B0',
  'zdjecia-do-dokumentow': 'Zdjęcia do dokumentów w Chorzowie',
  'tumbler-uv-kolor': 'Kubek termiczny z nadrukiem dookoła',
  'kubek-termiczny-grawer': 'Kubek termiczny z grawerem',
  'naklejki-uv-dtf': 'Naklejki UV DTF bez tła – arkusz 30×40',
  'ulotki-reklamowe': 'Ulotki reklamowe A6, A5, A4, DL – druk',
  'wizytowki-firmowe': 'Wizytówki firmowe – druk 90×50 i 85×55',
  'teczki-firmowe-a4': 'Teczki firmowe A4 z nadrukiem',
  'tablica-suchoscieralna-nadruk': 'Tablica suchościeralna z nadrukiem 90×60',
  'plakat-w-ramie-owz': 'Plakat w antyramie aluminiowej',
  'fine-art-baryta-photographique': 'Wydruk fine art – Canson Baryta Photographique',
  'fine-art-platine-fibre-rag': 'Wydruk fine art – Canson Platine Fibre Rag',
  'fine-art-rag-photographique': 'Wydruk fine art – Canson Rag Photographique',
  'fine-art-bfk-rives': 'Wydruk fine art – Canson Arches BFK Rives',
};

// Kategorie sklepu: t = <title>, d = meta description (H1 zostaje jak było, chyba że podano h).
export const CAT_SEO = {
  'prezenty-ze-zdjeciem': { t: 'Prezenty ze zdjęciem – kryształ 3D, obraz na płótnie', d: 'Prezenty ze zdjęciem: kryształ 3D ze zdjęciem, obraz ze zdjęcia na płótnie, zdjęcia na magnesach, łupku i akrylu. Podgląd przed produkcją, pracownia w Chorzowie.' },
  'prezenty-z-grawerem': { t: 'Prezenty z grawerem – breloczki, deski, szkło z imieniem', d: 'Prezenty z grawerem laserowym: breloczki z grawerem, deski do krojenia, karafki, naszyjniki i kryształy z imieniem lub dedykacją. Projekt do akceptacji, Chorzów.' },
  'slub-i-okazje': { t: 'Dekoracje na ślub i komunię – tablice, winietki, toppery', d: 'Tablice powitalne, plany stołów, winietki, toppery na tort, pamiątki komunijne i podziękowania dla rodziców – z imionami i datą. Pracownia w Chorzowie.' },
  'dla-firm': { t: 'Gadżety z logo i druk dla firm – Chorzów, Katowice', d: 'Upominki z logo, wizytówki, ulotki i teczki, szyldy, tabliczki i oznakowanie, naklejki na witryny. Faktura VAT, wycena w 24 h, pracownia w Chorzowie.' },
  'salony-beauty': { t: 'Szyldy, bony i oznakowanie dla salonów beauty', d: 'Dla salonów kosmetycznych i fryzjerskich: szyldy i logo z lustra, bony podarunkowe, stojaki QR „Oceń nas”, oznakowanie gabinetu i druk firmowy. Chorzów.' },
  'wspolnoty-i-spoldzielnie': { t: 'Oznakowanie budynków dla wspólnot i zarządców – Śląsk', d: 'Tablice z numerem domu i danymi zarządcy, regulaminy, numeracja lokali, tabliczki na skrzynki i znaki ppoż. – w jednym stylu dla wszystkich budynków. Faktura z terminem.' },
  'szkoly-i-przedszkola': { t: 'Dla szkół i przedszkoli – tablice, odblaski z logo, naklejki', d: 'Grafika na drzwi, banery na ogrodzenie, plakaty grup, naklejki na okna, tabliczki sal, odblaski z logo szkoły i przypinki. Projekt w cenie, pracownia w Chorzowie.' },
  'cmentarz-i-pogrzeb': { t: 'Klepsydry, zdjęcia nagrobne i tabliczki na krzyż – Chorzów', d: 'Klepsydry (nekrologi), zdjęcia nagrobne na porcelanie, tabliczki na krzyż z pleksi, obrazki pamiątkowe i szarfy na wieniec. Pilne zamówienia w 24 h, Chorzów.' },
  'sesje-i-zdjecia': { t: 'Zdjęcia do dokumentów i sesje zdjęciowe – Chorzów', d: 'Zdjęcia do dokumentów od ręki, sesje portretowe, rodzinne i plenerowe, fotografia produktowa i zdjęcia z drona. Pracownia przy ul. Okrężnej 98B w Chorzowie.' },
  'druk-wielkoformatowy': { t: 'Druk wielkoformatowy: banery, płyty PCV, Dibond – Chorzów', h: 'Wydruki wielkoformatowe', d: 'Banery, płyty PCV z nadrukiem, druk na Dibondzie i plexi, fototapety na wymiar, plakaty, naklejki i folie. HP Latex i druk UV w Chorzowie, blisko Katowic.' },
  'koszulki-kubki-gadzety': { t: 'Koszulki, bluzy, kubki i fartuchy z nadrukiem – Chorzów', h: 'Koszulki, kubki i gadżety', d: 'Bluza z własnym nadrukiem, koszulki z logo lub imieniem, fartuchy z nadrukiem, kubki ze zdjęciem, zawieszki zapachowe z nadrukiem. Kreator online, Chorzów.' },
  'dla-fotografow': { t: 'Wydruki fine art i druk pigmentowy (giclée) – Chorzów', h: 'Druk fine art i fotografia', d: 'Wydruki fine art – druk pigmentowy (giclée) na papierach Hahnemühle i ImPrime: Epson SureColor P9500, soft proof na EIZO, edycje Digigraphie®. Cennik A4–A0 online.' },
};

// Strony „Prezenty dla …” (RECIPIENTS w preview.js)
export const recTitle = (name) => `Prezenty ${name.charAt(0).toLowerCase() + name.slice(1)} – z imieniem, zdjęciem i grawerem`;

const zl = (v) => (Math.round(v * 100) / 100).toFixed(2).replace('.', ',').replace(',00', '') + ' zł';

// Cena do tytułu: „od 45 zł”, „79 zł/m²”, „149 zł / 50 szt.”; z promocją – cena po obniżce (to cena, którą klient zapłaci).
export function seoPrice(p) {
  if (!p.price) return '';
  const base = p.tiers ? p.tiers[0].p : +p.price;
  const k = p.promo ? p.promo.k : 1;
  const pt = String(p.priceText || '');
  const od = p.tiers || /^od\b/.test(pt) ? 'od ' : '';
  let unit = '';
  const m = pt.match(/zł\s*(\/\s*[^(|]+?)\s*(?:\(|$)/);
  if (m) unit = m[1].replace(/\s+/g, ' ').replace(/^\/\s*(m²|szt\.?|para|os\.?)$/, (_, u) => '/' + (u === 'szt' ? 'szt.' : u)).replace(/^\/ (?=\d)/, ' / ');
  const size = !p.tiers && (pt.match(/\((\d+[×x]\d+)\)/) || [])[1]; // „99 zł (40×60)” – cena dotyczy tego rozmiaru
  return od + zl(base * k) + unit + (size ? ` (${size})` : '');
}

const short = (n) => {
  let s = n.replace(/\s*\([^)]*\)/g, '').trim();
  if (s.length > 44) s = s.split(/ – | \/ |, |: /)[0];
  return s;
};

// Tytuł produktu ≤ 62 znaki: marka tylko gdy się mieści; zamiast ucinać – krótsza nazwa
export function seoTitle(p) {
  const name = PROD_T[p.slug] || p.name;
  const pr = p.price ? seoPrice(p) : 'wycena w 24 h';
  const B = ' | AiPrints.pl';
  const c = [`${name} – ${pr}${B}`, `${name} – ${pr}`, `${short(name)} – ${pr}${B}`, `${short(name)} – ${pr}`, `${name}${B}`, name, short(name)];
  return c.find((x) => x.length <= 62) || short(name).slice(0, 61).replace(/\s+\S*$/, '') + '…';
}

// Opis produktu: pierwsze zdanie opisu + cena; gdy zdanie jest długie – cena zaraz po nazwie (żeby nie wypadła przy ucięciu do ~158 znaków)
export function seoDesc(p, d0) {
  const pr = p.price ? seoPrice(p) : '';
  const tail = ' Robimy w pracowni w Chorzowie, podgląd przed produkcją, wysyłka w całej Polsce.';
  const dot = (s) => (/[.!?]$/.test(s) ? s : s + '.');
  if (!pr) return dot(d0) + ' Wycena w 24 h w dni robocze.' + tail;
  const pre = p.name + ' – ';
  if (d0.length > 100 && d0.startsWith(pre)) { const rest = d0.slice(pre.length); return `${p.name}, cena ${dot(pr)} ${dot(rest.charAt(0).toUpperCase() + rest.slice(1))}${tail}`; }
  return `${dot(d0)} Cena ${dot(pr)}${tail}`;
}
