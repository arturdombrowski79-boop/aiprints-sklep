#!/usr/bin/env python3
"""Kolejka ujęć produktów do ComfyUI (FLUX.2 [dev] + ReferenceLatent) – uruchamiać NA MACU.

  python3 kolejka.py [--max N] [--skip K] [--dry]          # dodaje do kolejki
  python3 kolejka.py --pobierz KATALOG                      # pobiera gotowe obrazy z /history (np. z koparki)
  COMFY=http://192.168.55.29:8180 python3 kolejka.py ...    # inny serwer (koparka, RTX 3090)
- --skip K: pomija pierwszych K produktów z listy (Mac bierze początek, koparka dalszą część),
- referencja jest wysyłana przez /upload/image, więc działa też na zdalnym serwerze,

- kolejność: reszta partii 2 (od litofania-lampka), potem manifest.json (bez kryształów),
- referencja = zdjęcie -1 produktu z aiprints.pl → ~/ComfyUI-Shared/input/ujecia/u_<slug>.jpg,
- 3 ujęcia (packshot, wnetrze, detal) → output/ujecia/<slug>__<ujecie>_*.png,
- pomija ujęcia, które już są w output (można uruchamiać ponownie po zamknięciu Comfy),
- same zdjęcia, bez animacji (decyzja Artura 6.12).
"""
import json, os, sys, glob, uuid, urllib.request, urllib.parse

COMFY = os.environ.get('COMFY', 'http://127.0.0.1:8188')
ROOT = os.path.expanduser(os.environ.get('COMFY_ROOT', '~/ComfyUI-Shared'))
IN, OUT = ROOT + '/input/ujecia', ROOT + '/output/ujecia'
SITE = 'https://aiprints.pl/'
HERE = os.path.dirname(os.path.abspath(__file__))

B2 = ['litofania-lampka', 'pieczatki-firmowe', 'tablica-suchoscieralna-nadruk', 'plakat-w-ramie-owz', 'logo-lustro', 'wizytownik-lustro',
      'kapibary-mikolaj-zawieszki', 'piernikowy-domek-zawieszka', 'bombka-azurowa-3d', 'kotek-figurka-3d', 'wazek-gietki-3d', 'doniczka-zaba-3d',
      'ozdoby-choinkowe-3d-4', 'platki-sniegu-3d-20', 'taca-swiateczna-3d', 'robot-przegubowy-3d', 'infinity-cube-3d', 'stojak-na-telefon-3d',
      'pojemnik-na-dlugopisy-3d', 'nawijak-na-kable-3d', 'fototapeta', 'plakat-mapa-2d', 'akryl-polaroid', 'swieca-szklo-imie', 'lupek-zdjecie',
      'puzzle-akryl-serce', 'fotopanel-aluminium', 'mapa-nieba', 'obraz-plotno', 'akryl-nasza-data', 'puzzle-zdjecie', 'poduszka-zdjecie',
      'brelok-akryl-zdjecie', 'akryl-bilet', 'okladka-magazynu', 'zdjecie-na-drewnie']
# zrobione/odrzucone wcześniej albo z osobnymi zdjęciami
SKIP = {'statuetka-krysztal', 'medale-grawer', 'zawieszka-krysztal-choinka', 'wizytowki-metalowe', 'otwieracz-karta', 'moneta-pamiatkowa',
        'niesmiertelnik', 'naszyjnik-grawer', 'bransoletka-stal', 'kubek-termiczny-grawer', 'dlugopis-led-grawer', 'podkladki-zestaw',
        'lampka-led-grawer', 'stojak-akryl-nadruk', 'cenowki-akryl'}

CTX = {
 'gift': ('standing on a light oak sideboard in a cosy bright Scandinavian living room, a wrapped gift box softly blurred behind', "held in a woman's hands"),
 'biz': ('standing on a white reception counter of a modern bright beauty salon', 'held in a hand'),
 'big': ('mounted on the wall of a bright modern room above a sofa', 'seen at an angle from close by on the wall'),
 'foto': ("on a photographer's light wooden desk next to a camera, soft window light", 'held in hands at a low angle'),
 'mem': ('on a stone surface with a white candle and a few white flowers, soft overcast light, calm and respectful', 'held gently in hands, soft light')}
KEEP = 'Use the exact product from the reference image: same shape, proportions, colours, text, photo and engraving - do not redraw or change them. '
NT = ' Do not add any text, letters, labels or logos that are not already on the product. Show only the product as it is sold: do not add stands, bases, plinths, frames, chains, ribbons, bows, greenery, capsules, clock faces, clock hands or any other accessory that could look like part of the product.'


def prompts(kind):
    ctx, det = CTX[kind]
    return {
     'packshot': KEEP + 'Professional e-commerce packshot of this product on a seamless very light grey background, soft even studio light, gentle natural shadow, product centred and fully visible, sharp focus, no other objects.' + NT,
     'wnetrze': KEEP + f'Realistic lifestyle photo: the product {ctx}. The product is the clear hero in the foreground, sharp, filling about half of the frame and fully visible; background softly blurred. Natural daylight, photorealistic.' + NT,
     'detal': KEEP + f'Realistic close-up photo, three-quarter view from a low angle: the product {det}. The whole product is visible and fills most of the frame, showing the material, edges and personalisation in sharp detail; soft blurred background. Photorealistic.' + NT}


def wf(slug, shot, text, seed):
    return {
     'unet': {'class_type': 'UNETLoader', 'inputs': {'unet_name': 'flux2_dev_fp8mixed.safetensors', 'weight_dtype': 'default'}},
     'clip': {'class_type': 'CLIPLoader', 'inputs': {'clip_name': 'mistral_3_small_flux2_fp8.safetensors', 'type': 'flux2'}},
     'vae': {'class_type': 'VAELoader', 'inputs': {'vae_name': 'flux2-vae-dev.safetensors'}},
     'txt': {'class_type': 'CLIPTextEncode', 'inputs': {'clip': ['clip', 0], 'text': text}},
     'fg': {'class_type': 'FluxGuidance', 'inputs': {'conditioning': ['txt', 0], 'guidance': 4}},
     'load0': {'class_type': 'LoadImage', 'inputs': {'image': f'ujecia/u_{slug}.jpg'}},
     'scale0': {'class_type': 'ImageScaleToTotalPixels', 'inputs': {'image': ['load0', 0], 'upscale_method': 'lanczos', 'megapixels': 1, 'resolution_steps': 16}},
     'enc0': {'class_type': 'VAEEncode', 'inputs': {'pixels': ['scale0', 0], 'vae': ['vae', 0]}},
     'ref0': {'class_type': 'ReferenceLatent', 'inputs': {'conditioning': ['fg', 0], 'latent': ['enc0', 0]}},
     'size': {'class_type': 'GetImageSize', 'inputs': {'image': ['scale0', 0]}},
     'sched': {'class_type': 'Flux2Scheduler', 'inputs': {'steps': 20, 'width': ['size', 0], 'height': ['size', 1]}},
     'lat': {'class_type': 'EmptyFlux2LatentImage', 'inputs': {'width': ['size', 0], 'height': ['size', 1], 'batch_size': 1}},
     'guider': {'class_type': 'BasicGuider', 'inputs': {'model': ['unet', 0], 'conditioning': ['ref0', 0]}},
     'noise': {'class_type': 'RandomNoise', 'inputs': {'noise_seed': seed}},
     'samp': {'class_type': 'KSamplerSelect', 'inputs': {'sampler_name': 'euler'}},
     'sca': {'class_type': 'SamplerCustomAdvanced', 'inputs': {'noise': ['noise', 0], 'guider': ['guider', 0], 'sampler': ['samp', 0], 'sigmas': ['sched', 0], 'latent_image': ['lat', 0]}},
     'dec': {'class_type': 'VAEDecode', 'inputs': {'samples': ['sca', 0], 'vae': ['vae', 0]}},
     'save': {'class_type': 'SaveImage', 'inputs': {'images': ['dec', 0], 'filename_prefix': f'ujecia/{slug}__{shot}'}}}


def arg(name, dflt=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else dflt


def upload(path, slug):
    b = uuid.uuid4().hex
    data = open(path, 'rb').read()
    body = (f'--{b}\r\nContent-Disposition: form-data; name="image"; filename="u_{slug}.jpg"\r\nContent-Type: image/jpeg\r\n\r\n').encode() + data + \
        (f'\r\n--{b}\r\nContent-Disposition: form-data; name="subfolder"\r\n\r\nujecia\r\n--{b}\r\nContent-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n--{b}--\r\n').encode()
    urllib.request.urlopen(urllib.request.Request(COMFY + '/upload/image', body, {'Content-Type': f'multipart/form-data; boundary={b}'})).read()


def pobierz(dest):
    os.makedirs(dest, exist_ok=True)
    h = json.load(urllib.request.urlopen(COMFY + '/history?max_items=100000'))
    n = 0
    for v in h.values():
        for o in v.get('outputs', {}).values():
            for im in o.get('images', []):
                if im.get('subfolder') != 'ujecia' or im.get('type') != 'output': continue
                f = f"{dest}/{im['filename']}"
                if os.path.exists(f): continue
                q = urllib.parse.urlencode({'filename': im['filename'], 'subfolder': 'ujecia', 'type': 'output'})
                open(f, 'wb').write(urllib.request.urlopen(f'{COMFY}/view?{q}').read()); n += 1
    # historia znika przy restarcie ComfyUI – szukamy też plików po nazwie (/view)
    for j in json.load(open(HERE + '/manifest.json')):
        for sh in ('packshot', 'wnetrze', 'detal'):
            for k in range(1, 4):
                fn = f"{j['slug']}__{sh}_{k:05d}_.png"; f = f'{dest}/{fn}'
                if os.path.exists(f): continue
                q = urllib.parse.urlencode({'filename': fn, 'subfolder': 'ujecia', 'type': 'output'})
                try: data = urllib.request.urlopen(f'{COMFY}/view?{q}', timeout=30).read()
                except Exception: break
                open(f, 'wb').write(data); n += 1
    print('pobrano', n, 'do', dest)


def main():
    if '-h' in sys.argv or '--help' in sys.argv: return print(__doc__)
    if '--pobierz' in sys.argv: return pobierz(os.path.expanduser(arg('--pobierz')))
    mx = int(arg('--max', 10**9)); sk = int(arg('--skip', 0))
    done = [OUT] + [os.path.expanduser(d) for d in (arg('--done'),) if d]
    dry = '--dry' in sys.argv
    man = {j['slug']: j for j in json.load(open(HERE + '/manifest.json'))}
    order = [s for s in B2 if s in man] + [s for s in man if s not in B2]
    order = [s for s in order if s not in SKIP and not s.startswith('krysztal-')][sk:]
    os.makedirs(IN, exist_ok=True)
    n = 0; miss = []
    for slug in order:
        if n >= mx: break
        j = man[slug]
        todo = [sh for sh in ('packshot', 'wnetrze', 'detal') if not any(glob.glob(f'{d}/{slug}__{sh}_*.png') for d in done)]
        if not todo: continue
        ref = f'{IN}/u_{slug}.jpg'
        if not os.path.exists(ref):
            try:
                urllib.request.urlretrieve(SITE + j['src'], ref)
            except Exception as e:
                miss.append(f'{slug}: {e}'); continue
        if not dry and not COMFY.startswith('http://127.0.0.1'): upload(ref, slug)
        P = prompts(j['kind'])
        for i, sh in enumerate(('packshot', 'wnetrze', 'detal')):
            if sh not in todo: continue
            if not dry:
                body = json.dumps({'prompt': wf(slug, sh, P[sh], 7100 + i), 'client_id': 'aiprints-ujecia'}).encode()
                urllib.request.urlopen(urllib.request.Request(COMFY + '/prompt', body, {'Content-Type': 'application/json'})).read()
            n += 1
        print(slug, todo, flush=True)
    print('w kolejce:', n, 'brak referencji:', miss)


if __name__ == '__main__':
    main()
