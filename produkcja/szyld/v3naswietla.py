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
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v3print as VP

def transom_qr(out, w, h, s, sub, col, img, url, qcap, qsize=190, fg=PAPER):
    """Naświetle: zdjęcie po lewej, napis, po prawej biała ramka z kodem QR."""
    c = S.page(out, w, h, col)
    pw = h
    cover(c, img, -S.B, -S.B, pw + S.B, h + 2*S.B)
    bh = qsize + qsize * 0.11 * 1.5
    qx = w - 45 - qsize
    c.saveState(); c.translate(0, 0); VP.qrbox(c, qx, (h - bh) / 2, qsize, url, qcap); c.restoreState()
    x = pw + 45; Wt = qx - 45 - x
    z1 = min(fit(s[0], 'ITb', Wt), fit(s[1], 'ITb', Wt))
    z2 = fit(sub, 'IT', Wt)
    tot = 2 * cap(z1) + 30 + 50 + cap(z2)
    y = h / 2 + tot / 2 - cap(z1)
    T(c, s[0], x, y, 'ITb', z1, fg); T(c, s[1], x, y - cap(z1) - 30, 'ITb', z1, fg)
    T(c, sub, x, y - 2 * cap(z1) - 30 - 50 - cap(z2) + cap(z1), 'IT', z2, fg)
    c.showPage(); c.save()

if 'ns' in which: transom_qr(O + 'naswietle-srodek.pdf', 990, 380, ['DRUK 3D', 'NA ZAMÓWIENIE'], 'wgraj plik – wycena od ręki', gen.M_, I + os.environ.get('I3', 'v3_n3d.png'),
                             'https://aiprints.pl/druk-3d?utm_source=witryna&utm_medium=qr&utm_campaign=naswietle-3d', 'WYCEŃ WYDRUK')
if 'np' in which: transom_col(O + 'naswietle-prawe.pdf', 990, 400, ['BANERY', 'I NAKLEJKI'], 'druk wielkoformatowy · fototapety', gen.C_, I + os.environ.get('IW', 'v3_nwf.png'))
print('ok', which)
