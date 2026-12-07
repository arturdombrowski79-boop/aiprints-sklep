"""Lista zadań: dla każdego produktu 3 ujęcia (Flux 2 dev, referencja = obecne zdjęcie -1) + animacja (Wan 2.2 TI2V).
Wyjście: produkcja/ujecia/manifest.json – kolejność: zapas z magazynu → gotowe prezenty → prezenty → reszta."""
import json, os, re
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
c = json.load(open(B + '/src/data/catalog.json')); P = c['products'] if 'products' in c else c
P = [p for p in P if p.get('kind') != 'service' and not p.get('hidden')]
MAG = ['krysztal-zdjecie','krysztal-slub','krysztal-pupil','statuetka-krysztal','medale-grawer','zawieszka-krysztal-choinka','wizytowki-metalowe',
       'otwieracz-karta','moneta-pamiatkowa','niesmiertelnik','naszyjnik-grawer','bransoletka-stal','kubek-termiczny-grawer','dlugopis-led-grawer',
       'podkladki-zestaw','lampka-led-grawer','stojak-akryl-nadruk','cenowki-akryl','litofania-lampka','pieczatki-firmowe',
       'tablica-suchoscieralna-nadruk','plakat-w-ramie-owz','logo-lustro','wizytownik-lustro']
ORDER = {'gotowe-prezenty':1,'prezenty-ze-zdjeciem':2,'prezenty-z-grawerem':3,'slub-i-okazje':4,'koszulki-kubki-gadzety':5,'na-swieta':6,
         'odbitki-zdjec':7,'dla-fotografow':8,'salony-beauty':9,'dla-firm':10,'druk-wielkoformatowy':11,'szkoly-i-przedszkola':12,
         'wspolnoty-i-spoldzielnie':13,'cmentarz-i-pogrzeb':14}
CTX = {
 'gift': ('standing on a light oak sideboard in a cosy, bright Scandinavian living room, a wrapped gift box and a small plant softly blurred behind',
          'held in a woman\'s hands, close-up, showing the details of the material and the personalisation'),
 'biz':  ('in a modern bright beauty salon reception / small office, mounted or placed exactly where it is used, people-free',
          'close-up detail of the edge, material and finish of the product, macro lens'),
 'big':  ('mounted on the wall / storefront exactly where such a print is used, wide realistic shot, people-free',
          'close-up detail of the print surface and edge, showing print sharpness and material texture'),
 'foto': ('framed or laid out on a photographer\'s light wooden desk next to a camera, soft window light',
          'close-up of the paper texture and print detail at a low angle, macro lens'),
 'mem':  ('in a calm, respectful setting – on a stone surface with a white candle and a few white flowers, soft overcast light, no people',
          'close-up detail of the engraving and material, soft light'),
}
def kind(p):
    c = p['cat']
    if c in ('salony-beauty','dla-firm','wspolnoty-i-spoldzielnie','szkoly-i-przedszkola'): return 'biz'
    if c == 'druk-wielkoformatowy': return 'big'
    if c in ('dla-fotografow','odbitki-zdjec'): return 'foto'
    if c == 'cmentarz-i-pogrzeb': return 'mem'
    return 'gift'
KEEP = 'Use the exact product from the reference image: same shape, proportions, colours, text, photo and engraving – do not redraw or change them.'
jobs = []
for p in sorted(P, key=lambda p: (0 if p['slug'] in MAG else 1, MAG.index(p['slug']) if p['slug'] in MAG else ORDER.get(p['cat'], 20), -p.get('score', 0))):
    k = kind(p); ctx, det = CTX[k]
    name = re.sub(r'\s+', ' ', p['name'])
    jobs.append({'slug': p['slug'], 'name': name, 'src': p['img'], 'kind': k, 'shots': {
        'packshot': f'{KEEP} Professional e-commerce packshot of the product ({name}) on a seamless very light grey background, soft even studio light, gentle natural shadow, product centred and fully visible, sharp focus, no other objects, no text added.',
        'wnetrze':  f'{KEEP} Realistic lifestyle photo of the product ({name}) {ctx}. Natural daylight, shallow depth of field, photorealistic, no text added.',
        'detal':    f'{KEEP} Realistic photo: {det}. The product is {name}. Photorealistic, shallow depth of field, no text added.'},
      'anim': f'Slow smooth cinematic camera push-in and slight orbit around the product ({name}); the product, its text, photo and engraving stay sharp and unchanged; soft light reflections move across the surface; steady, elegant product commercial, no people, no new objects.'})
json.dump(jobs, open(os.path.dirname(__file__) + '/manifest.json', 'w'), ensure_ascii=False, indent=1)
print(len(jobs), [j['slug'] for j in jobs[:30]])
