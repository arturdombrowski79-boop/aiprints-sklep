# Lektor: mp3 z Higgsfield (zip lub katalog) -> audio/vo/<fmt>-<id>.wav, potem ścieżka vo.wav ułożona wg timeline (docs/timeline.json).
# Użycie (z katalogu produkcja/prez-lokale):  python3 tools_vo.py [zip_albo_katalog_z_mp3]
# Potem: python3 tools_timeline.py (gdy zmieniły się długości) i mix (patrz README w dzienniku).
import json, os, subprocess, sys, tempfile, zipfile, shutil
SR = 48000
src = sys.argv[1] if len(sys.argv) > 1 else None
os.makedirs('audio/vo', exist_ok=True)
if src:
    d = src
    if zipfile.is_zipfile(src):
        d = tempfile.mkdtemp(); zipfile.ZipFile(src).extractall(d)
    for f in os.listdir(d):
        if f.endswith('.mp3'):
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(d, f), '-ac', '1', '-ar', str(SR),
                            f'audio/vo/{f[:-4]}.wav'], check=True)
            print('wav', f[:-4])
    if os.path.exists('audio/vo/PLACEHOLDER-cisza'): os.remove('audio/vo/PLACEHOLDER-cisza')
tl = json.load(open('docs/timeline.json'))['plan']
for fmt, out, film in (('tv', 'audio/vo.wav', 'film.json'), ('phone', '../film-lokale/audio/vo.wav', '../film-lokale/film.json')):
    total = json.load(open(film))['duration']
    ins, flt = [], []
    for i, sc in enumerate(tl[fmt]):
        ins += ['-i', f'audio/vo/{fmt}-{sc["id"]}.wav']
        ms = int(round(sc['vo'] * 1000))
        flt.append(f'[{i}:a]aresample={SR},adelay={ms}:all=1[a{i}]')
    n = len(tl[fmt])
    graph = ';'.join(flt) + ';' + ''.join(f'[a{i}]' for i in range(n)) + f'amix=inputs={n}:normalize=0,apad,atrim=0:{total},pan=stereo|c0=c0|c1=c0[o]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', graph, '-map', '[o]', '-ar', str(SR), out], check=True)
    print('->', out)
