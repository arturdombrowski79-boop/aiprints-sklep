#!/usr/bin/env python3
"""Packshoty do plansz TV (FLUX.2 [dev] + ReferenceLatent) na koparce – uruchamiać z Maca (sieć lokalna).

  COMFY=http://192.168.55.29:8180 python3 kolejka_tv.py [--max N] [--dry]     # dodaje na koniec kolejki
  COMFY=http://192.168.55.29:8180,http://192.168.55.29:8184 python3 kolejka_tv.py   # kilka 3090 – produkty rozdzielane po kolei
  COMFY=... python3 kolejka_tv.py --pobierz ~/Downloads/Claude_Projekty/tv        # ściąga gotowe (output/tv)
- referencja = najlepsze zdjęcie ze sklepu (-f1 packshot, gdy jest, inaczej -1) z aiprints.pl,
- 1 ujęcie na produkt, 1536×1152 (1,8 MP), produkt duży (~85% kadru), jasnoszare tło, bez dopisanych napisów,
- pomija produkty z gotowym packshotem -f1 w sklepie (chyba że --wszystkie) i te, które już są w output/tv (po nazwie pliku) i w katalogu --done.
"""
import json, os, sys, uuid, urllib.request, urllib.parse, urllib.error

SERVERS = [s.strip() for s in os.environ.get('COMFY', 'http://192.168.55.29:8180').split(',') if s.strip()]
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SITE = 'https://aiprints.pl/'
W, H = 1536, 1152
PROMPT = ('Use the exact product from the reference image: same shape, proportions, colours, text, photo and engraving - do not redraw or change them. '
          'Professional e-commerce packshot for a large TV screen: the product is large, centred and fills about 85 percent of the frame height, fully visible, '
          'on a seamless very light grey background, soft even studio light, gentle natural shadow, tack-sharp focus, no other objects. '
          'Do not add any text, letters, labels or logos that are not already on the product.')


def wf(slug, seed):
    return {
     'unet': {'class_type': 'UNETLoader', 'inputs': {'unet_name': 'flux2_dev_fp8mixed.safetensors', 'weight_dtype': 'default'}},
     'clip': {'class_type': 'CLIPLoader', 'inputs': {'clip_name': 'mistral_3_small_flux2_fp8.safetensors', 'type': 'flux2'}},
     'vae': {'class_type': 'VAELoader', 'inputs': {'vae_name': 'flux2-vae-dev.safetensors'}},
     'txt': {'class_type': 'CLIPTextEncode', 'inputs': {'clip': ['clip', 0], 'text': PROMPT}},
     'fg': {'class_type': 'FluxGuidance', 'inputs': {'conditioning': ['txt', 0], 'guidance': 4}},
     'load0': {'class_type': 'LoadImage', 'inputs': {'image': f'tv/r_{slug}.jpg'}},
     'scale0': {'class_type': 'ImageScaleToTotalPixels', 'inputs': {'image': ['load0', 0], 'upscale_method': 'lanczos', 'megapixels': 1, 'resolution_steps': 16}},
     'enc0': {'class_type': 'VAEEncode', 'inputs': {'pixels': ['scale0', 0], 'vae': ['vae', 0]}},
     'ref0': {'class_type': 'ReferenceLatent', 'inputs': {'conditioning': ['fg', 0], 'latent': ['enc0', 0]}},
     'sched': {'class_type': 'Flux2Scheduler', 'inputs': {'steps': 24, 'width': W, 'height': H}},
     'lat': {'class_type': 'EmptyFlux2LatentImage', 'inputs': {'width': W, 'height': H, 'batch_size': 1}},
     'guider': {'class_type': 'BasicGuider', 'inputs': {'model': ['unet', 0], 'conditioning': ['ref0', 0]}},
     'noise': {'class_type': 'RandomNoise', 'inputs': {'noise_seed': seed}},
     'samp': {'class_type': 'KSamplerSelect', 'inputs': {'sampler_name': 'euler'}},
     'sca': {'class_type': 'SamplerCustomAdvanced', 'inputs': {'noise': ['noise', 0], 'guider': ['guider', 0], 'sampler': ['samp', 0], 'sigmas': ['sched', 0], 'latent_image': ['lat', 0]}},
     'dec': {'class_type': 'VAEDecode', 'inputs': {'samples': ['sca', 0], 'vae': ['vae', 0]}},
     'save': {'class_type': 'SaveImage', 'inputs': {'images': ['dec', 0], 'filename_prefix': f'tv/{slug}'}}}


def arg(n, d=None):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d


def products():
    cat = json.load(open(os.path.join(ROOT, 'src/data/catalog.json')))
    out = []
    for p in cat['products']:
        if p.get('hidden') or not p.get('price'): continue
        g = p.get('gallery') or [p['img']]
        f1 = next((x for x in g if x.endswith('-f1.jpg')), None)
        if f1 and '--wszystkie' not in sys.argv: continue  # ma już packshot z koparki (8.12) – plansza z niego
        out.append((p['slug'], f1 or p['img']))
    return out


def exists(srv, slug):
    q = urllib.parse.urlencode({'filename': f'{slug}_00001_.png', 'subfolder': 'tv', 'type': 'output'})
    try: urllib.request.urlopen(f'{srv}/view?{q}', timeout=15).read(1); return True
    except Exception: return False


def upload(srv, data, slug):
    b = uuid.uuid4().hex
    body = (f'--{b}\r\nContent-Disposition: form-data; name="image"; filename="r_{slug}.jpg"\r\nContent-Type: image/jpeg\r\n\r\n').encode() + data + \
        (f'\r\n--{b}\r\nContent-Disposition: form-data; name="subfolder"\r\n\r\ntv\r\n--{b}\r\nContent-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n--{b}--\r\n').encode()
    urllib.request.urlopen(urllib.request.Request(srv + '/upload/image', body, {'Content-Type': f'multipart/form-data; boundary={b}'})).read()


def pobierz(dest):
    os.makedirs(dest, exist_ok=True); n = 0
    for slug, _ in products():
        f = f'{dest}/{slug}.png'
        if os.path.exists(f): continue
        for srv in SERVERS:
            q = urllib.parse.urlencode({'filename': f'{slug}_00001_.png', 'subfolder': 'tv', 'type': 'output'})
            try: data = urllib.request.urlopen(f'{srv}/view?{q}', timeout=30).read()
            except Exception: continue
            open(f, 'wb').write(data); n += 1; break
    print('pobrano', n, 'do', dest)


def main():
    if '-h' in sys.argv or '--help' in sys.argv: return print(__doc__)
    if '--pobierz' in sys.argv: return pobierz(os.path.expanduser(arg('--pobierz')))
    mx = int(arg('--max', 10**9)); dry = '--dry' in sys.argv
    done = os.path.expanduser(arg('--done', '') or '')
    n = 0
    for i, (slug, ref) in enumerate(products()):
        if n >= mx: break
        if done and os.path.exists(f'{done}/{slug}.png'): continue
        srv = SERVERS[n % len(SERVERS)]
        if any(exists(s, slug) for s in SERVERS): continue
        if not dry:
            try: data = urllib.request.urlopen(SITE + ref, timeout=30).read()
            except Exception as e: print('brak zdjęcia', slug, e); continue
            upload(srv, data, slug)
            body = json.dumps({'prompt': wf(slug, 4200 + i), 'client_id': 'aiprints-tv'}).encode()
            urllib.request.urlopen(urllib.request.Request(srv + '/prompt', body, {'Content-Type': 'application/json'})).read()
        n += 1; print(srv, slug, flush=True)
    print('w kolejce:', n)


if __name__ == '__main__':
    main()
