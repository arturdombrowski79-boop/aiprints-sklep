# Nakłada prawdziwe rolki (assets/vid) na ekrany telefonów w wyrenderowanym filmie.
# python3 tools_overlay.py tv|phone <wejście.mp4> <wyjście.mp4>
import json, sys, subprocess
fmt, src, out = sys.argv[1:4]
T = json.load(open('docs/timeline.json'))
plan = {s['id']: s for s in T['plan'][fmt]}; S = T['slots'][fmt]
jobs = []  # (vid, x, y, w, h, radius, t_start, t_end)
def nxt(sid):
    ids = [s['id'] for s in T['plan'][fmt]]; i = ids.index(sid)
    return T['plan'][fmt][i + 1]['t0'] if i + 1 < len(ids) else plan[sid]['t0'] + plan[sid]['d']
if fmt == 'tv':
    for r in S['rolki']: jobs.append((r['v'], r['x'], r['y'], r['w'], r['h'], 34, plan['rolki']['t0'] + 1.2, nxt('rolki')))
    r = S['druk']; jobs.append((r['v'], r['x'], r['y'], r['w'], r['h'], 36, plan['druk']['t0'] + 1.1, nxt('druk')))
else:
    for r in S['rolki']: jobs.append((r['v'], r['x'], r['y'], r['w'], r['h'], 28, plan['plan']['t0'] + 1.6, nxt('plan')))
inp = ['-i', src]; fc = []; last = '0:v'
for i, (v, x, y, w, h, rad, a, b) in enumerate(jobs):
    inp += ['-i', f'assets/vid/{v}.mp4']
    # zaokrąglone rogi: maska alfa z geq
    fc.append(f"[{i+1}:v]scale={w}:{h},setpts=PTS-STARTPTS+{a}/TB,format=yuva420p,geq=lum='p(X,Y)':cb='p(X,Y)':cr='p(X,Y)':a='if(gt(abs(X-{w}/2)-({w}/2-{rad}),0)*gt(abs(Y-{h}/2)-({h}/2-{rad}),0),if(lte(hypot(abs(X-{w}/2)-({w}/2-{rad}),abs(Y-{h}/2)-({h}/2-{rad})),{rad}),255,0),255)'[v{i}]")
    fc.append(f"[{last}][v{i}]overlay={x}:{y}:enable='between(t,{a},{b})':eof_action=pass[o{i}]"); last = f'o{i}'
cmd = ['ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', ';'.join(fc), '-map', f'[{last}]', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', '30', out]
subprocess.run(cmd, check=True); print('ok', out)
