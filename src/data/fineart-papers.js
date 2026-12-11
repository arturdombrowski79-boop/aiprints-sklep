// Papiery fine art na /dla-fotografow. Ceny formatów biorą się z catalog.json (slug) – te same liczy serwer.
// stock: formaty dostępne od ręki mimo order (German Etching – arkusze A3+ kupione 30.11).
// Ceny papierów na zamówienie (Artur 30.11): A4 35 zł, A3 59 zł (odpad arkusza/rolki + tusz); A2–A0 bez zmian.
// order: true = papieru nie ma w pracowni (Artur, 30.11: na miejscu Photo Rag Baryta i ImPrime) – sprowadzamy na zamówienie, +2–4 dni.
// Koszt papieru: centrumpapieru.pl, rola 44" (1118 mm), stan 27.11.2026 – cena wydruku proporcjonalna do Photo Rag Baryta.
// digi: papier, którego używamy do edycji Digigraphie® (lista Epson – potwierdzamy przy zamówieniu edycji).
// 11.12 (Artur): za dużo papierów – zostają te na stanie (Photo Rag Baryta, German Etching A4–A3, ImPrime) + 2 Hahnemühle na zamówienie z Centrum Papieru (Photo Rag 308, William Turner). Canson i Epson Cotton usunięte.
export const PAPERS = [
  {
    slug: 'fine-art-bawelna', group: 'baryt', name: 'Hahnemühle Photo Rag Baryta', g: 315, base: '100% bawełna + baryt', surface: 'połysk barytowy', white: 'jasna biel', digi: true, star: true,
    lead: 'Najgłębsza czerń, jaką da się uzyskać w druku pigmentowym.',
    desc: 'Bawełniany papier muzealny z warstwą siarczanu baru – wygląda i pachnie jak klasyczna odbitka barytowa z ciemni, ale ma trwałość papieru bawełnianego. Lekki połysk daje bardzo szeroką tonalność, a czerń jest gęsta i aksamitna.',
    best: 'fotografia czarno-biała, portret, reportaż, edycje kolekcjonerskie',
  },
  {
    slug: 'fine-art-photo-rag', order: true, group: 'mat', name: 'Hahnemühle Photo Rag', g: 308, base: '100% bawełna', surface: 'gładki mat, delikatna struktura filcu', white: 'jasna biel', digi: true,
    lead: 'Najpopularniejszy papier fine art na świecie.',
    desc: 'Miękki, matowy papier bawełniany, na którym kolory są spokojne, a przejścia tonalne bardzo płynne. Nie odbija światła, więc dobrze wygląda w każdym oświetleniu i za szkłem. Uniwersalny wybór, gdy nie wiesz, od czego zacząć.',
    best: 'krajobraz, portret, reprodukcje, portfolio',
  },
  {
    slug: 'fine-art-william-turner', order: true, group: 'faktura', name: 'Hahnemühle William Turner', g: 310, base: '100% bawełna', surface: 'wyraźna faktura papieru akwarelowego', white: 'naturalna biel, bez wybielaczy', digi: true,
    lead: 'Faktura prawdziwego papieru akwarelowego.',
    desc: 'Czerpany na sicie papier z wyraźną, ręcznie wyczuwalną strukturą, nazwany na cześć angielskiego malarza. Naturalna, ciepła biel bez rozjaśniaczy optycznych sprawia, że wydruk wygląda jak praca na papierze, a nie jak zdjęcie.',
    best: 'reprodukcje akwareli i rysunku, nastrojowy krajobraz, grafika artystyczna',
  },
  {
    slug: 'fine-art-german-etching', order: true, stock: ['A4', 'A3'], group: 'faktura', name: 'Hahnemühle German Etching', g: 310, base: 'alfa-celuloza, czerpany na sicie', surface: 'aksamitna faktura papieru graficznego', white: 'ciepła biel', digi: true,
    lead: 'Papier graficzny o aksamitnej fakturze.',
    desc: 'Klasyczny papier do grafiki warsztatowej, przygotowany do druku pigmentowego. Ma delikatną, regularną strukturę i ciepły ton – nadaje pracom charakter odbitki graficznej. Dobra cena przy papierze o tak szlachetnym wyglądzie.',
    best: 'reprodukcje grafik i obrazów, ilustracja, czarno-biała fotografia artystyczna',
  },
  {
    slug: 'fine-art-imprime', group: 'mat', name: 'ImPrime Premium MC230 / 260 Bright White', g: 230, base: 'papier powlekany', surface: 'gładki mat', white: 'jasna biel', digi: false,
    lead: 'Matowy papier do plakatu, ilustracji i próbnych wydruków.',
    desc: 'Nie jest papierem bawełnianym, ale ma czystą biel, równą matową powierzchnię i dobrze trzyma kolor. Sprawdza się tam, gdzie liczy się cena: plakaty, ilustracje, prezentacje portfolio i próby kolorów przed drukiem na papierze muzealnym.',
    best: 'plakat, ilustracja, portfolio, wydruk próbny',
  },
];
export const GROUPS = [['mat', 'Matowe bawełniane'], ['faktura', 'Z fakturą – papiery artystyczne'], ['baryt', 'Barytowe – jak odbitka z ciemni']];
