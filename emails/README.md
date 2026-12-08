# Szablony maili AiPrints.pl

Nadawca: zamowienia@aiprints.pl · Reply-To: kontakt@aiprints.pl · kopia do archiwum.
Pola {{…}} uzupełnia backend. Źródło: src/data/emails.js (podgląd: panel → Maile do klientów).

- **potwierdzenie.html** – Potwierdzenie zamówienia (umowy) (zaraz po opłaceniu). Temat: „Zamówienie {{no}} przyjęte – potwierdzenie”. Załączniki: Regulamin-AiPrints.pdf (wersja z dnia zamówienia); Formularz-odstapienia.pdf – gdy w zamówieniu jest produkt bez personalizacji
- **kod.html** – Kod logowania do konta (gdy klient loguje się w /konto (e-mail z zamówienia) albo w /przymierz-zdjecie (każdy e-mail)). Temat: „Kod logowania: {{code}} – AiPrints.pl”
- **projekt.html** – Projekt do akceptacji (gdy wgrasz podgląd w panelu). Temat: „Twój projekt jest gotowy – zamówienie {{no}}”
- **produkcja.html** – Projekt zaakceptowany – w produkcji (po akceptacji klienta). Temat: „Zaczynamy produkcję – zamówienie {{no}}”
- **wyslane.html** – Paczka wysłana (tracking) (po nadaniu w Apaczce). Temat: „Twoja paczka jest w drodze – {{no}}”
- **wiadomosc.html** – Wiadomość do klienta (z panelu zamówienia – dowolna wiadomość pracowni (np. papier zamówiony, pytanie o projekt)). Temat: „Wiadomość w sprawie zamówienia {{no}}”
- **odbior.html** – Gotowe do odbioru (przy odbiorze w pracowni, gdy zamówienie jest gotowe). Temat: „Zamówienie {{no}} gotowe do odbioru”
- **faktura.html** – Faktura (po wystawieniu (program do faktur / KSeF)). Temat: „Faktura {{invoice}} do zamówienia {{no}}”. Załączniki: Faktura-{{nr}}.pdf
- **doreczone.html** – Doręczone + prośba o opinię (3 dni po doręczeniu). Temat: „Jak Ci się podoba? – {{no}}”
- **odstapienie.html** – Potwierdzenie odstąpienia od umowy (od razu po kliknięciu „Potwierdzam odstąpienie”). Temat: „Otrzymaliśmy Twoje odstąpienie od umowy – {{no}}”
- **newsletter.html** – Newsletter – potwierdź zapis (po zapisie w stopce lub zaznaczeniu zgody w kasie (double opt-in)). Temat: „Potwierdź zapis do newslettera AiPrints.pl”
- **przypomnienie.html** – Przypomnienie o nieopłaconym zamówieniu (jeden raz, ok. 3 godziny po przejściu do płatności, jeśli zamówienie nie zostało opłacone (tylko 8:00–21:00; api/remind.php)). Temat: „Twoje zamówienie {{no}} czeka na płatność”
- **reklamacja.html** – Reklamacja przyjęta (po zgłoszeniu reklamacji). Temat: „Reklamacja {{rma}} przyjęta – zamówienie {{no}}”
