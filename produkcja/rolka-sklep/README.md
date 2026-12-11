# Rolka „Jak zamówić w sklepie – krok po kroku” (9:16, z lektorem)

Dla starszych klientów: wolne tempo, duże napisy, podświetlenie i „palec” w miejscu kliknięcia, zbliżenie na klikany element.

1. `bash tools/build.sh` i `python3 produkcja/rolka-sklep/serve.py prod` (port 8765, czyste adresy).
2. `node rec.cjs` – Playwright, telefon 360×560 (klatki 860×1338 do /tmp/rs/rec, `manifest.json`). `api/ping.php` podstawiony jako „Stripe live”, żeby kasa wyglądała jak na aiprints.pl. Przykładowe zdjęcie klienta: wycinek `img/hero/zdjecie-akryl.jpg` (wizualizacja AI) jako /tmp/rs/zdjecie-rodzice.jpg.
3. Lektor: `vo.json` → Higgsfield text2speech_v2 (elevenlabs, klon „Artur AiPrints”), długości do `dur.json`. Sprawdzać wymowę faster-whisper (medium) – lektor potrafi zgubić słowo.
4. `python3 comp.py manifest.json dur.json out.mp4` (potrzebne obok: fonts/ i logo-white.png z produkcja/montaz-filmu) – film bez dźwięku + `out-timeline.json` (start kwestii = t0 + 0,35 s).
5. Miks w sandboxie Higgsfield (ffmpeg): kwestie z adelay wg timeline, `music.py` 16% z sidechain, loudnorm −14 LUFS. Plik bez dźwięku przenosi się do sandboxa przez raw.githubusercontent.com (commit na gałęzi, potem usunąć).
