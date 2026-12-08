#!/bin/bash
# mix.sh obraz.mp4 music.wav out.mp4 – lektor vo1..vo6.mp3 (w katalogu bieżącym) na początkach scen, muzyka cicho pod spodem
set -e
V=$1; M=$2; OUT=$3
S=(0 5 9.5 14.5 20 25); E=(5 9.5 14.5 20 25 29.5)
in=""; f=""; lab=""
for i in 0 1 2 3 4 5; do
  n=$((i+1)); d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 vo$n.mp3)
  room=$(python3 -c "print(${E[$i]}-${S[$i]}-0.45)")
  tempo=$(python3 -c "d=$d;r=$room;print(max(1.0,min(1.3,d/r)))")
  ms=$(python3 -c "print(int((${S[$i]}+0.25)*1000))")
  echo "vo$n: ${d}s, miejsce ${room}s, tempo $tempo"
  in="$in -i vo$n.mp3"; f="$f[$((n+1)):a]atempo=$tempo,adelay=$ms|$ms,volume=1.6[v$n];"; lab="$lab[v$n]"
done
ffmpeg -y -loglevel error -i "$V" -i "$M" $in -filter_complex "$f${lab}amix=inputs=6:normalize=0[vo];[vo]asplit[vo1][vo2];[1:a]volume=0.55[m];[m][vo1]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[md];[md][vo2]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
