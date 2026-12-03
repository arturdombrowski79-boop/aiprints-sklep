# Gotowe prezenty – Dzień Babci i Dziadka (2.12.2026)

Lista zadań dla Artura (Claude Docs): https://claude.ai/artifact/AAoV7JahzbdDqQ3Ya2ku6j

SVG: **czerwony = cięcie**, **niebieski = grawer**, szary = opis (nie wycinać). Tekst zamieniony na krzywe.

| Plik | Produkt | Materiał |
|---|---|---|
| serce-najlepsza-babcia.svg, serce-najlepszy-dziadek.svg | Serce „Najlepsza Babcia / Najlepszy Dziadek na świecie” | sklejka 3 mm, szer. 110 mm, otwór Ø5 na wstążkę |
| arkusz-breloki-24szt-300x200.svg (pojedyncze: brelok-*.svg) | Brelok „Super Babcia / Super Dziadek” 62×26 | sklejka lub dąb 3 mm; najpierw grawer, potem cięcie |
| deska-kuchnia-babci-grawer.svg | Deska „Kuchnia Babci” | tylko grawer; pole 180×110 wyśrodkować na desce |
| lampka-dla-babci.svg, lampka-dla-dziadka.svg | Lampka LED „Dla Ciebie, Babciu / Dziadku” | pleksi 5 mm, płyta 140×190 + stopka 118×10 (podstawka prostokątna 3000K); grawer już w lustrze – od tyłu |
| kubek-*-300dpi.png | Kubek „Najlepsza Babcia / Najlepszy Dziadek” | sublimacja 200×85 mm, lustro w sterowniku |

Generator: `python3 gotowe.py <katalog_wyjściowy>` – fonty z google/fonts do `/tmp/fonts/` (GreatVibes-Regular.ttf, InterTight[wght].ttf jako `InterTight%5Bwght%5D.ttf`, InstrumentSerif-Regular.ttf), wymaga fonttools i rsvg-convert.

## Brelok „Babcia / Dziadek + imiona wnuków” (3.12.2026, produkt personalizowany)
Własny projekt AiPrints (pomysł z Atomm „keychain for mom” – plików Atomm nie używamy, więc bez podawania autora).
`python3 brelok_wnuki.py <out.svg> "Babcia" "Zosia, Antek, Lena" serce|tag` – imiona dzielone na linie i dopasowane do kształtu (4,2 → 2,8 mm).
- **serce** 60 mm, otwór Ø4,5 w lewym „uszku” – do ok. 5 imion,
- **tag** 70×34 mm, otwór po lewej – do ok. 8 imion.
Sklejka lub dąb 3 mm; najpierw grawer, potem cięcie. Wzory i podgląd: AiPrints_Reklamy/Gotowe prezenty/Brelok z imionami wnukow (`--wzory <katalog>`).
