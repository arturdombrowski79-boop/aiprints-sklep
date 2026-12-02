"""Naświetla do frontu v3d (2.12): środkowe „DRUK 3D NA ZAMÓWIENIE” (magenta), prawe „BANERY I NAKLEJKI” (cyan).
Lewe (logo) i paski na okna – v2print.py (nl, pas). Wymaga /tmp/szyld (v2.py, szyld.py) i /tmp/teczka/gen.py = teczka-a4.py.
Użycie: cd /tmp/szyld && B=20 O=<out>/ I=<katalog_zdjec>/ I3=v3_n3d.png IW=v3_nwf.png python3 v3naswietla.py ns np"""
import os, sys
sys.path.insert(0, '/tmp/szyld')
which = sys.argv[1:] or ['ns', 'np']
sys.argv = ['x']; os.environ.setdefault('MOTYW', 'kolor')
import v2, szyld as S
from v2 import *
S.B = float(os.environ.get('B', '0')); O = os.environ['O']; I = os.environ['I']
os.makedirs(O, exist_ok=True)
if 'ns' in which: transom_col(O + 'naswietle-srodek.pdf', 990, 380, ['DRUK 3D', 'NA ZAMÓWIENIE'], 'figurki · ozdoby · breloki', gen.M_, I + os.environ.get('I3', 'v3_n3d.png'))
if 'np' in which: transom_col(O + 'naswietle-prawe.pdf', 990, 400, ['BANERY', 'I NAKLEJKI'], 'druk wielkoformatowy · fototapety', gen.C_, I + os.environ.get('IW', 'v3_nwf.png'))
print('ok', which)
