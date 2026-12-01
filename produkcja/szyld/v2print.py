import os, sys
sys.argv=['x']; os.environ.setdefault('MOTYW','kolor')
sys.path.insert(0,'/tmp/szyld')
import v2, szyld as S
from v2 import *
S.B = 20; O = '/tmp/szyld/print/'; os.makedirs(O, exist_ok=True); I = '/tmp/szyld/img/'
which = sys.stdin.read().split()
if 'lewe' in which: entrance(O + 'drzwi-lewe.pdf', 820, 1850, I + 'drzwi_fineart.jpg')
if 'srodek' in which: promo(O + 'drzwi-srodek.pdf', 850, 1850, I + 'drzwi_k9.jpg', gen.M_, ['Prezenty', 'ze zdjęciem'],
          [('Kryształy 3D ze zdjęciem', ''), ('Grawer na łupku i metalu', ''), ('Lampki LED z grawerem', ''),
           ('Obrazy na płótnie', '')], 'Robimy na miejscu, w Chorzowie.')
if 'prawe' in which: promo(O + 'drzwi-prawe.pdf', 850, 1850, I + 'drzwi_firmy.jpg', gen.C_, ['Reklama', 'dla firm'],
          [('Tabliczki i tablice', ''), ('Statuetki i nagrody', ''), ('Monety i grawer', ''),
           ('Katalogi, ulotki, naklejki', '')], 'firmy@aiprints.pl', foot_icon='mail')
if 'nl' in which: transom_logo(O + 'naswietle-lewe.pdf', 990, 585)
if 'ns' in which: transom_col(O + 'naswietle-srodek.pdf', 990, 380, ['ODBITKI', 'I FINE ART'], 'druk pigmentowy · giclée', gen.M_, I + 'naswietle_fineart.jpg', fy=0.6, fx=0.4)
if 'np' in which: transom_col(O + 'naswietle-prawe.pdf', 990, 400, ['DRUK 3D', 'I GRAWER'], 'figurki · ozdoby · zawieszki', gen.C_, I + 'naswietle_3d.jpg', fy=0.5, fx=0.15)
if 'pas' in which:
    for n in (1, 2): band_y(O + f'pasek-okno-{n}.pdf', 1760, 140, 'DRUK 3D NA ZAMÓWIENIE  ·  ZAJRZYJ DO ŚRODKA')
print('ok', which)
