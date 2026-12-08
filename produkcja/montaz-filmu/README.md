# Montaż filmu – rolka/relacja 30 s i zdjęcia produktu (8.12.2026)
Animacja z kodu z prawdziwych kadrów filmów Artura (miniatury i podglądy z kanału Artur Tata – bez twarzy dzieci).
- `python3 reel.py out.mp4` – obraz 1080×1920, 30 kl/s, 29,5 s (relacja FB max 30 s); `--sheet sheet.jpg` – podgląd 8 klatek. Cena na planszy: env `CENA="299 zł"`.
- `python3 music.py music.wav` – podkład syntezowany (bez licencji).
- `mix.sh` – lektor (klon głosu Artura z Higgsfield, 6 fragmentów vo1..vo6.mp3) + muzyka ściszona pod lektorem → gotowe mp4.
- `python3 card.py` – zdjęcia produktu montaz-filmu-1/-2.jpg (1200×900).
Fonty: Inter Display (OFL), Instrument Serif z ../prez-lokale/fonts.
