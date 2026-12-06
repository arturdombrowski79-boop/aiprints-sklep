# timeline.js z docs/vo.json. Długości scen: z plików lektora audio/vo/<fmt>-<id>.wav (gdy są) albo szacunek 14,5 zn./s.
import json, re, os, subprocess
vo = json.load(open('docs/vo.json'))
MIN = {'tv': {'hook': 8, 'problem': 12.5, 'kto': 10.5, 'sprzet': 15.5, 'rolki': 15, 'posty': 10, 'kalendarz': 18.5, 'google': 16.5, 'druk': 10.5, 'pakiety': 17.5, 'cta': 13},
       'phone': {'hello': 7, 'sprzet': 6.5, 'plan': 8, 'google': 6, 'ceny': 8, 'cta': 9}}
LEAD, TAIL = 0.5, 1.0
def dur(path):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path]))
def chunks(s):
    parts = [p.strip() for p in re.split(r'(?<=[.?!])\s+', s) if p.strip()]
    out = []
    for p in parts:
        while len(p) > 78:
            cut = max(p.rfind(', ', 0, 78), p.rfind(': ', 0, 78))
            if cut < 18: cut = p.rfind(' ', 0, 70)
            out.append(p[:cut + 1].strip()); p = p[cut + 1:].strip()
        out.append(p)
    return [c for c in out if c.replace('ej aj prints kropka pe el', '').strip(' .')] or out
plan = {}
for fmt in ('tv', 'phone'):
    t = 0; arr = []
    for sid, s in vo[fmt]:
        wav = f'audio/vo/{fmt}-{sid}.wav'
        vd = dur(wav) if os.path.exists(wav) else len(s) / 14.5
        d = max(MIN[fmt][sid], LEAD + vd + TAIL)
        cs = [c.replace('ej aj prints kropka pe el.', 'AiPrints.pl').replace('ej aj prints', 'AiPrints.pl') for c in chunks(s)]
        tot = sum(len(c) for c in cs); a = LEAD; subs = []
        for c in cs:
            b = a + vd * len(c) / tot; subs.append({'a': round(a, 2), 'b': round(b + 0.25, 2), 's': c}); a = b
        arr.append({'id': sid, 't0': round(t, 2), 'd': round(d, 2), 'vo': round(t + LEAD, 2), 'subs': subs}); t += d
    plan[fmt] = arr
    print(fmt, round(t, 1))
SLOTS = {
  'tv': {'rolki': [{'v': 'r1', 'x': 690, 'y': 200, 'w': 340, 'h': 604, 'label': 'Fine art – proces'},
                   {'v': 'r2', 'x': 1080, 'y': 200, 'w': 340, 'h': 604, 'label': 'Produkt z bliska'},
                   {'v': 'r3', 'x': 1470, 'y': 200, 'w': 340, 'h': 604, 'label': 'Kulisy pracowni'}],
         'druk': {'v': 'druk', 'x': 170, 'y': 240, 'w': 360, 'h': 640}},
  'phone': {'rolki': [{'v': 'r1', 'x': 90, 'y': 600, 'w': 280, 'h': 498}, {'v': 'r2', 'x': 400, 'y': 600, 'w': 280, 'h': 498}, {'v': 'r3', 'x': 710, 'y': 600, 'w': 280, 'h': 498}]},
}
open('timeline.js', 'w').write('// generowane: python3 tools_timeline.py\nexport const TV = ' + json.dumps(plan['tv'], ensure_ascii=False) + ';\nexport const PHONE = ' + json.dumps(plan['phone'], ensure_ascii=False) + ';\nexport const SLOTS = ' + json.dumps(SLOTS, ensure_ascii=False) + ';\n')
json.dump({'plan': plan, 'slots': SLOTS}, open('docs/timeline.json', 'w'), ensure_ascii=False, indent=1)
