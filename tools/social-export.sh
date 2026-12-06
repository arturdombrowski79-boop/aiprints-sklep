#!/usr/bin/env bash
# Eksport gotowego filmu pod media społecznościowe (SDR, Rec.709).
#
#   bash tools/social-export.sh <preset> wejscie.mov [wyjscie.mp4]
#
# Presety (pion 9:16, 1080x1920, H.264 High, AAC 48 kHz):
#   reels   – Instagram + Facebook rolka (i relacja)   ~16 Mb/s, maks. 20
#   tiktok  – TikTok                                     ~16 Mb/s, maks. 20
#   shorts  – YouTube Shorts                             ~20 Mb/s, maks. 25
#   google  – wizytówka Google (maks. 30 s, 75 MB)       ~12 Mb/s, ucina do 30 s
#   www     – plik na aiprints.pl (mały, szybki)         CRF 24, maks. 6 Mb/s
#   master  – kopia robocza do archiwum / dalszego montażu (CRF 12)
#
# Zasady (ustalone 6.12.2026):
#  * Na social media zawsze SDR. HDR (HEVC 10 bit HLG) tylko na YouTube (długie filmy) i TV –
#    do tego jest osobna procedura (filmy z wycieczek). Instagram/Facebook/TikTok
#    pokazują HDR różnie na różnych telefonach (przepalone albo wyblakłe), a w rolkach
#    mieszamy ujęcia z telefonu z grafikami i AI, które są SDR.
#  * Źródło HDR (iPhone HLG/Dolby Vision, Sony ZV-E1 HLG, PQ) wykrywane automatycznie
#    i mapowane do SDR: zscale → linear (npl=100) → tonemap hable → bt709.
#  * Wysoki bitrate na wejściu: platformy i tak kompresują ponownie, więc wgrany plik
#    musi być czysty. Wcześniejsze rolki miały 3–6,7 Mb/s (CRF ~23) – po drugiej
#    kompresji Mety/TikToka wychodziły „kwadraty”.
#  * Kodowanie: CRF z limitem (capped CRF) – proste ujęcia nie puchną, trudne
#    (ruch, ziarno, ciemne gradienty) dostają do limitu. Klatka kluczowa co 1 s.
#
# Opcje przez zmienne środowiskowe:
#   FPS=30        liczba klatek (30 domyślnie; 25 lub 60 jeśli całość tak nagrana)
#   FIT=cover     cover = wypełnij kadr 9:16 (przytnij boki), pad = dopasuj z czarnym tłem
#   SIZE=1080x1920  rozmiar (np. 1080x1350 dla posta 4:5, 1080x1080 kwadrat)
#   TONEMAP=auto  auto / on / off (wymuś lub wyłącz mapowanie HDR→SDR)
#   NPL=100       jasność odniesienia przy mapowaniu (mniejsza = jaśniej, np. 80)
#
# Wymaga ffmpeg z zscale (libzimg) – Homebrew: brew install ffmpeg.
set -euo pipefail

preset="${1:-}"; in="${2:-}"
if [[ -z "$preset" || -z "$in" ]]; then sed -n '2,32p' "$0"; exit 1; fi
[[ -f "$in" ]] || { echo "Brak pliku: $in" >&2; exit 1; }
base="${in%.*}"
out="${3:-${base}-${preset}.mp4}"

FPS="${FPS:-30}"; FIT="${FIT:-cover}"; SIZE="${SIZE:-1080x1920}"
TONEMAP="${TONEMAP:-auto}"; NPL="${NPL:-100}"
W="${SIZE%x*}"; H="${SIZE#*x}"

[[ "$(ffmpeg -hide_banner -filters 2>/dev/null)" == *' zscale '* ]] || {
  echo "Ten ffmpeg nie ma filtra zscale (libzimg). Zainstaluj: brew install ffmpeg" >&2; exit 1; }

# --- wykrycie HDR ---
trc=$(ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer -of csv=p=0 "$in" || true)
prim=$(ffprobe -v error -select_streams v:0 -show_entries stream=color_primaries -of csv=p=0 "$in" || true)
hdr=0
case "$trc" in arib-std-b67|smpte2084) hdr=1;; esac
[[ "$TONEMAP" == on ]] && hdr=1
[[ "$TONEMAP" == off ]] && hdr=0

if (( hdr )); then
  tin=$([[ "$trc" == smpte2084 ]] && echo smpte2084 || echo arib-std-b67)
  color="zscale=tin=${tin}:pin=bt2020:min=bt2020nc:t=linear:npl=${NPL},format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv"
  echo "Źródło HDR ($trc / $prim) → mapowanie do SDR Rec.709"
else
  color="null"
fi

if [[ "$FIT" == pad ]]; then
  geom="scale=${W}:${H}:force_original_aspect_ratio=decrease:flags=lanczos:out_color_matrix=bt709:out_range=tv,pad=${W}:${H}:(ow-iw)/2:(oh-ih)/2:black"
else
  geom="scale=${W}:${H}:force_original_aspect_ratio=increase:flags=lanczos:out_color_matrix=bt709:out_range=tv,crop=${W}:${H}"
fi
vf="${color},${geom},fps=${FPS},format=yuv420p,setsar=1"

# --- ustawienia presetów ---
extra=()
case "$preset" in
  reels|tiktok) crf=16; max=20M; buf=40M; ab=320k ;;
  shorts)       crf=15; max=25M; buf=50M; ab=320k ;;
  google)       crf=18; max=14M; buf=28M; ab=192k; extra=(-t 30) ;;
  www)          crf=24; max=6M;  buf=12M; ab=128k ;;
  master)       crf=12; max=60M; buf=120M; ab=320k ;;
  *) echo "Nieznany preset: $preset (reels|tiktok|shorts|google|www|master)" >&2; exit 1 ;;
esac
gop=$FPS

# dźwięk: jeśli brak ścieżki, dodaj ciszę (część platform odrzuca filmy bez audio)
if [[ -n "$(ffprobe -v error -select_streams a:0 -show_entries stream=index -of csv=p=0 "$in")" ]]; then
  ain=(); amap=(-map 0:v:0 -map 0:a:0)
else
  ain=(-f lavfi -i anullsrc=r=48000:cl=stereo); amap=(-map 0:v:0 -map 1:a:0 -shortest)
fi

ffmpeg -hide_banner -y -i "$in" "${ain[@]}" "${amap[@]}" "${extra[@]}" \
  -vf "$vf" \
  -c:v libx264 -preset slow -profile:v high -level:v 4.2 \
  -crf "$crf" -maxrate "$max" -bufsize "$buf" \
  -g "$gop" -keyint_min "$gop" -sc_threshold 0 -bf 2 \
  -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
  -c:a aac -b:a "$ab" -ar 48000 -ac 2 \
  -movflags +faststart \
  "$out"

br=$(ffprobe -v error -show_entries format=bit_rate,duration,size -of default=nw=1 "$out" | tr '\n' ' ')
echo "Gotowe: $out  ($br)"
if [[ "$preset" == google ]]; then
  sz=$(stat -c%s "$out" 2>/dev/null || stat -f%z "$out")
  (( sz < 75*1024*1024 )) || echo "UWAGA: plik > 75 MB – wizytówka Google go nie przyjmie" >&2
fi
