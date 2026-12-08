#!/bin/bash
# Animowane plansze MP4 (4K, 8 s): produkt przybliża się o ZOOM (domyślnie 14%), panel z ceną i QR stoi.
# Użycie: bash produkcja/tv/anim.sh <out_dir> [slug…]   (plansze renderowane z FILLK=0.82, żeby po przybliżeniu produkt nie był ucięty)
set -e
OUT=$1; shift; ZOOM=${ZOOM:-0.14}; T=${T:-8}
D=$(dirname "$0"); TMP=$(mktemp -d)
FILLK=0.82 python3 "$D/plansze.py" "$TMP" "$@"
mkdir -p "$OUT"
for f in "$TMP"/*.png; do
  n=$(basename "$f" .png); fr=$((T*30))
  ffmpeg -y -loglevel error -loop 1 -t $T -framerate 30 -i "$f" -filter_complex \
   "[0:v]crop=2520:2160:0:0,scale=5040:4320,zoompan=z='1+$ZOOM*(1-cos(PI*on/$fr))/2':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=2520x2160:fps=30[z];[0:v][z]overlay=0:0,format=yuv420p" \
   -c:v libx264 -preset medium -crf 20 -r 30 -movflags +faststart "$OUT/${n#[0-9][0-9][0-9]-}.mp4"
  echo "$OUT/${n#[0-9][0-9][0-9]-}.mp4"
done
rm -rf "$TMP"
