// „Przymierz zdjęcie” – sceny podglądu (tylko po zalogowaniu, zdjęcie nie opuszcza przeglądarki).
// box: pole zdjęcia w px obrazu sceny [x1, y1, x2, y2]; quad: opcjonalnie 4 rogi (LG, PG, PD, LD) dla ujęć pod kątem; shade = cieniowanie (multiply), front = to, co przed zdjęciem,
// mask = kształt produktu; fx: engrave (grawer 3D w szkle K9), sticker (naklejka po obrysie z białym marginesem).
// Pliki: public/img/przymierz/ (generuje produkcja/przymierz/prep.py). Nową scenę dodać tu + w prep.py.
// Później: styl AI (obraz olejny, akwarela) liczony na farmie w pracowni – hak STYLE w scripts/przymierz.js.
const P = 'img/przymierz/';
export const SCENES = [
  { id: 'krysztal', name: 'Kryształ K9 z grawerem 3D', slug: 'krysztal-zdjecie', img: P + 'k9.jpg', w: 1024, h: 768, box: [338, 104, 686, 640], fx: 'engrave', note: 'Grawer laserowy wewnątrz szkła – zdjęcie w odcieniach bieli.' },
  { id: 'fototapeta', name: 'Fototapeta na ścianę', slug: 'fototapeta', img: P + 'tapeta.jpg', w: 1024, h: 768, box: [0, 0, 1024, 690], shade: P + 'tapeta-shade.jpg', front: P + 'tapeta-front.webp', note: 'Na wymiar ściany, flizelina lub samoprzylepna.' },
  { id: 'szklo', name: 'Obraz na szkle akrylowym', slug: 'druk-uv-na-plycie', img: P + 'szklo.jpg', w: 1024, h: 768, box: [150, 66, 903, 526], front: P + 'szklo-front.webp', note: 'Druk UV na plexi z połyskiem, na dystansach.' },
  { id: 'lupek', name: 'Zdjęcie na łupku', slug: 'lupek-zdjecie', img: P + 'lupek.jpg', w: 1024, h: 768, box: [120, 92, 910, 604], shade: P + 'lupek-shade.jpg', mask: P + 'lupek-mask.png', note: 'Druk UV na naturalnym kamieniu – faktura zostaje widoczna.' },
  { id: 'naklejka', name: 'Naklejka po obrysie', slug: 'naklejki-po-obrysie', img: P + 'laptop.jpg', w: 1024, h: 768, box: [140, 133, 880, 632], fx: 'sticker', note: 'Wycięta po kształcie, z białym marginesem.' },
  { id: 'plotno', name: 'Obraz na płótnie', slug: 'obraz-plotno', img: P + 'plotno.jpg', w: 1024, h: 1024, box: [190, 85, 750, 905], quad: [[190, 120], [748, 85], [750, 905], [195, 845]], shade: P + 'plotno-shade.jpg', note: 'Płótno na blejtramie, gotowe do powieszenia.' },
  { id: 'fotopanel', name: 'Fotopanel na aluminium', slug: 'fotopanel-aluminium', img: P + 'fotopanel.jpg', w: 1024, h: 1024, box: [81, 210, 942, 813], front: P + 'fotopanel-front.webp', note: 'Sztywny panel z połyskiem.' },
  { id: 'puzzle', name: 'Puzzle ze zdjęciem', slug: 'puzzle-zdjecie', img: P + 'puzzle.jpg', w: 1024, h: 1024, box: [81, 188, 942, 834], shade: P + 'puzzle-shade.jpg', note: 'Puzzle z Twojego zdjęcia.' },
  { id: 'poduszka', name: 'Poduszka ze zdjęciem', slug: 'poduszka-zdjecie', img: P + 'poduszka.jpg', w: 1024, h: 1024, box: [43, 71, 992, 948], shade: P + 'poduszka-shade.jpg', hi: P + 'poduszka-hi.jpg', disp: P + 'poduszka-disp.jpg', dk: 7, mask: P + 'poduszka-mask.png', note: 'Poszewka z nadrukiem, miękka w dotyku.' },
];
