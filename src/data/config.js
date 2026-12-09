// Ustawienia sklepu – zmieniasz tutaj, przebudowujesz i gotowe.
export const SEASON = false;               // true = pokaż dział „Na święta” (np. od października 2027)
export const LEAD = '5–10 dni roboczych';   // czas wykonania po akceptacji projektu
export const PREVIEW = '2 dni robocze';     // do kiedy wysyłamy podgląd projektu
// Przerwa w pracy pracowni: komunikat pokazuje się automatycznie od `show` do `to`.
export const BREAK = { show: '2026-12-01', from: '2026-12-21', to: '2027-01-07', resume: '8 stycznia' };
// Gotowe prezenty (kind=ready) przed świętami: do `to` włącznie pokazujemy „zamów do … – wyślemy przed świętami” (decyzja Artura 2.12.2026). Po tej dacie komunikat znika sam.
// pers = ostatni dzień zamówień personalizowanych z wysyłką przed przerwą (decyzja Artura 8.12)
export const XMAS = { to: '2026-12-17', label: '17 grudnia', pers: '2026-12-11' };
// rabat za zapis do newslettera (kod nl_code w api/config.php – ustawia Artur; tu tylko tekst na stronie)
export const NL_PCT = 7;
// Statystyki i reklamy – wpisz identyfikatory, gdy założysz konta. Puste = nic się nie ładuje.
export const GA4_ID = 'G-R03DHVLXMW';      // np. 'G-XXXXXXXXXX' (Google Analytics 4 / Google Ads przez gtag)
export const ADS_ID = 'AW-18592432895';  // tag Google Ads (konwersja „Zakup” = wejście na /dziekujemy)
export const ADS_LEAD = 'AW-18592432895/11I2COmC2sAdEP-FyKFF';  // konwersja „Kontakt – telefon, WhatsApp, formularz” (27.11.2026)
export const ADS_BUY = 'AW-18592432895/Rv3gCM-un8EdEP-FyKFF';  // konwersja „Zakup – opłacone zamówienie (kwota)” (28.11.2026): tylko status paid na /dziekujemy, z kwotą i nr zamówienia; stara „Zakup” (URL /dziekujemy) = dodatkowa
export const META_PIXEL = '1459923272271488';  // np. '123456789012345'

// Promocja (Omnibus): przy obniżce pokazujemy najniższą cenę z 30 dni przed jej startem – liczona z data/price-history.json.
// Po `until` promocja znika sama (przebudowa sklepu o północy przez GitHub Actions + zabezpieczenie w przeglądarce).
// Uwaga: obniżka ma sens prawny dopiero, gdy produkt był wcześniej sprzedawany w cenie regularnej (min. 30 dni na żywej stronie).
export const PROMO = {
  on: true, pct: 5, from: '2026-11-23', until: '2026-12-31', name: 'Na koniec roku −5%',
  // 29.11 (Artur): większa obniżka dla szybkich prezentów droższych niż na Allegro – {slug: %}; reszta z listy slugs ma pct
  extra: { "kubek-magiczny": 10, "obraz-plotno": 10, "naszyjnik-grawer": 10, "deska-do-krojenia": 10, "lampka-led-grawer": 10 },
  // 40 produktów o najwyższym zysku na godzinę pracy (data/baza-produktow.csv); bez cennika dla zarządców
  slugs: ["fine-art-druk", "krysztal-slub", "numery-stol-podstawka", "plakat-mapa-2d", "karafka-grawer", "fotopanel-aluminium", "lusterko-logo", "krysztal-zdjecie", "krysztal-pupil", "mapa-nieba", "numery-stol-lustro", "krysztal-pamiatkowy", "naszyjnik-grawer", "bransoletka-stal", "lupek-zdjecie", "jelen-sklejka", "statuetka-krysztal", "fototapeta", "puzzle-akryl-serce", "statuetka-3-kody", "tablica-nauka-imienia", "tabliczki-pomieszczenia", "odbitki-polaroid", "tablica-rejestracyjna", "napis-recepcja", "akryl-polaroid", "logo-lustro", "zestaw-higieniczny", "wc-komplet", "termos-logo", "swieca-szklo-imie", "podziekowania-rodzice", "wizytowki-lakier-3d", "wydruk-w-ramie", "wydruk-wystawowy", "portfolio-box", "kubek-magiczny", "plakat-wielkoformatowy"],
};

// profile w mediach społecznościowych (puste = ukryte); używane w stopce, na stronie kontakt i w danych dla Google (sameAs)
export const SOCIAL = { facebook: 'https://www.facebook.com/AIPrintsPL/', instagram: 'https://www.instagram.com/aiprints.pl/', tiktok: 'https://www.tiktok.com/@aiprints.pl', youtube: 'https://www.youtube.com/@aiprintspl' };

// Opinie o pracowni w Google (wizytówka) – PRAWDZIWE dane, aktualizować ręcznie po sprawdzeniu wizytówki.
// To ocena całej pracowni, nie produktu – nie wolno jej podawać jako oceny produktu ani w danych strukturalnych produktu.
export const GOOGLE_RATING = { score: '5,0', count: 12, checked: '2026-11-27', url: 'https://www.google.com/maps/place/?q=place_id:ChIJxS3jtSfTFkcRKZ--r8yWHqA' };

// Film (rolka 9:16) na karcie produktu z przyciskiem „Kup teraz” na filmie. {slug: {src, poster}}
// Montaż filmu – przykłady: publiczne filmy Artura na YouTube (kanał „Artur Tata”, zgoda Artura 8.12). l – lektor: true / false / null (nie podajemy)
export const MONTAZ_FILMY = [
  { t: 'Dubaj', id: '_PsNbYxJy4s', l: true },
  { t: 'Wenecja', id: 'D6JX5ipH5FE', l: false },
  { t: 'Wenecja w minutę – rolka 60 s', id: 'XAJTZ9LIHcI', l: false },
  { t: 'USA', id: 'Mfr2s9TloKQ', l: null },
];
export const PRODUCT_VIDEO = {
  'statuetka-krysztal': { src: 'video/produkty/statuetka-krysztal.mp4', poster: 'img/hf/statuetka-krysztal-f1.jpg', ai: true },
  'medale-grawer': { src: 'video/produkty/medale-grawer.mp4', poster: 'img/hf/medale-grawer-f1.jpg', ai: true },
  'zawieszka-krysztal-choinka': { src: 'video/produkty/zawieszka-krysztal-choinka.mp4', poster: 'img/hf/zawieszka-krysztal-choinka-f1.jpg', ai: true },
  'kalendarz-adwentowy-mikolaj': { src: 'pliki/rolki/kalendarz-adwentowy.mp4', poster: 'img/hf/kalendarz-adwentowy-mikolaj-film.jpg' },
  // tag – napis na filmie (domyślnie „Film z pracowni”)
  'montaz-filmu': { src: 'pliki/rolki/montaz-filmu.mp4', poster: 'img/hf/montaz-filmu-film.jpg', tag: 'Zobacz, jak to działa' },
};
