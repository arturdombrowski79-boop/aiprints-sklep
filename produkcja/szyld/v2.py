"""Front v2 (1.12, uwagi Artura): każde drzwi mają inną rolę.
Lewe (wejście) = informacja: godziny, odbiór, telefon, adres, QR. Środek = prezenty z cenami. Prawe = dla firm.
Naświetla na pełnym kolorze nad drzwiami, paski na żółtym."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('MOTYW', 'kolor')
import szyld as S
from szyld import gen, mm, T, fit, cover, K, PAPER

def L_(c, s, x, y, z, col, f='IT'): T(c, s, x, y, f, z, col)
def cap(z): return z * 0.3528 * 0.72

def entrance(out, w, h, img):
    c = S.page(out, w, h, PAPER)
    L = 60; R = w - 60; W = R - L
    ph = 380
    cover(c, img, -S.B, h - ph, w + 2*S.B, ph + S.B, fy=0.45)
    gen.stripe(c, h - ph - 14, -S.B, w + S.B, h=14, gap=0)
    # godziny – na wysokości oczu
    y = h - ph - 150
    L_(c, 'GODZINY OTWARCIA', L, y, fit('GODZINY OTWARCIA', 'ITs', W * 0.75), K, 'ITs')
    zh = fit('pn–pt 9:00–15:00', 'ITb', W)
    y -= cap(zh) + 70
    L_(c, 'pn–pt 9:00–15:00', L, y, zh, K, 'ITb')
    zs = fit('w innych godzinach – po uzgodnieniu', 'IT', W)
    y -= cap(zs) + 45
    L_(c, 'w innych godzinach – po uzgodnieniu', L, y, zs, (0, 0, 0, 0.75))
    # odbiór – żółte pole z telefonem
    top = y - 70; bh = 330
    c.setFillColorCMYK(*gen.Y_); c.rect(-S.B*mm, (top - bh)*mm, (w + 2*S.B)*mm, bh*mm, fill=1, stroke=0)
    z1 = fit('Nie zastałeś nas?', 'IS', W)
    yy = top - 30 - cap(z1)
    L_(c, 'Nie zastałeś nas?', L, yy, z1, K, 'IS')
    z2 = fit('Zadzwoń – umówimy odbiór zamówienia.', 'IT', W)
    yy -= cap(z2) + 40
    L_(c, 'Zadzwoń – umówimy odbiór zamówienia.', L, yy, z2, K)
    zp = fit('609 040 274', 'ITb', W - 120)
    yy -= cap(zp) + 45
    ic = cap(zp) * 1.1
    gen.icon(c, 'tel', L, yy - (ic - cap(zp)) / 2, ic, K)
    L_(c, '609 040 274', L + ic + 25, yy, zp, K, 'ITb')
    # adres + zamówienia online + QR
    yb = top - bh - 70
    qs = 210
    gen.qr(c, 'https://aiprints.pl/?utm_source=drzwi', R - qs, yb - qs, qs, pad=0)
    zt = fit('Zamów online 24/7', 'ITs', W - qs - 40)
    L_(c, 'Zamów online 24/7', L, yb - cap(zt), zt, K, 'ITs')
    za = zt * 0.82
    for i, (k_, t_) in enumerate([('www', 'aiprints.pl'), ('pin', 'Okrężna 98B')]):
        yl = yb - cap(zt) - 70 - i * (cap(za) + 40) - cap(za)
        gen.icon(c, k_, L, yl - cap(za) * 0.1, cap(za) * 1.2, K)
        L_(c, t_, L + cap(za) * 1.2 + 20, yl, za, K)
    tg = 'PREZENTY · DRUK · GRAWER · FINE ART'
    T(c, tg, w / 2, 190, 'ITs', fit(tg, 'ITs', W), K, anchor='c')
    gen.stripe(c, -S.B, -S.B, w + S.B, h=40, gap=0)
    c.showPage(); c.save()

def promo(out, w, h, img, col, title, rows, foot, fy=0.5, foot_icon=None):
    c = S.page(out, w, h, col)
    fg = PAPER
    L = 60; R = w - 60; W = R - L
    ph = 760
    cover(c, img, -S.B, h - ph, w + 2*S.B, ph + S.B, fy=fy)
    zt = min(fit(t, 'IS', W) for t in ['ze zdjęciem'])
    lt = cap(zt) * 1.35
    y = h - ph - 70 - cap(zt)
    for i, s in enumerate(title): L_(c, s, L, y - i * lt, zt, fg, 'IS')
    y = y - (len(title) - 1) * lt - 110
    zr = 138
    for name, price in rows:
        c.setFillColorCMYK(*fg); c.rect(L*mm, (y + cap(zr) * 0.25)*mm, 16*mm, 16*mm, fill=1, stroke=0)
        L_(c, name, L + 40, y, zr, fg)
        if price: T(c, price, R, y, 'ITb', zr, fg, anchor='r')
        y -= cap(zr) + 52
    zf = min(fit(foot, 'ITs', W - (70 if foot_icon else 0)), 125)
    yf = 110
    if foot_icon:
        gen.icon(c, foot_icon, L, yf - cap(zf) * 0.1, cap(zf) * 1.2, fg); L_(c, foot, L + cap(zf) * 1.2 + 20, yf, zf, fg, 'ITs')
    else: L_(c, foot, L, yf, zf, fg, 'ITs')
    c.showPage(); c.save()

def transom_col(out, w, h, s, col, fg=PAPER):
    c = S.page(out, w, h, col)
    z = min(fit(s, 'ITb', w - 140), 300)
    T(c, s, w / 2, h / 2 - cap(z) / 2, 'ITb', z, fg, anchor='c')
    c.showPage(); c.save()

def band_y(out, w, h, s):
    c = S.page(out, w, h, gen.Y_)
    for i, col in enumerate([gen.C_, gen.M_, gen.K_]):
        c.setFillColorCMYK(*col); c.rect((60 + i * 40)*mm, (h/2 - 15)*mm, 30*mm, 30*mm, fill=1, stroke=0)
    x0 = 60 + 3*40 + 40
    z = min(fit(s, 'ITb', w - x0 - 60), 210)
    T(c, s, x0, h / 2 - cap(z) / 2, 'ITb', z, K)
    c.showPage(); c.save()

if __name__ == '__main__':
    S.B = float(os.environ.get('BLEED', 0)); O = os.environ.get('OUTDIR', '/tmp/szyld/out/'); os.makedirs(O, exist_ok=True)
    I = os.environ.get('IMGD', '/tmp/szyld/img/')
    entrance(O + 'drzwi-lewe.pdf', 820, 1850, I + 'drzwi_fineart.jpg')
    promo(O + 'drzwi-srodek.pdf', 850, 1850, I + 'drzwi_k9.jpg', gen.M_, ['Prezenty', 'ze zdjęciem'],
          [('Kryształ 3D', 'od 229 zł'), ('Zdjęcie na łupku', '99 zł'), ('Lampka LED', 'od 89 zł'),
           ('Obraz na płótnie', 'od 99 zł'), ('Odbitki 10×15', 'od 1,20 zł')], 'Robimy na miejscu, w Chorzowie.')
    promo(O + 'drzwi-prawe.pdf', 850, 1850, I + 'drzwi_wielko.jpg', gen.C_, ['Reklama', 'dla firm'],
          [('Szyldy i kasetony', ''), ('Folie na witryny', ''), ('Tablice Dibond i PCV', ''),
           ('Banery i roll-upy', ''), ('Druk wielkoformatowy', '')], 'firmy@aiprints.pl', foot_icon='mail')
    S.transom(O + 'naswietle-lewe.pdf', 990, 585, 'logo')
    transom_col(O + 'naswietle-srodek.pdf', 990, 380, 'PREZENTY ZE ZDJĘCIEM', gen.M_)
    transom_col(O + 'naswietle-prawe.pdf', 990, 400, 'REKLAMA DLA FIRM', gen.C_)
    for n in (1, 2): band_y(O + f'pasek-okno-{n}.pdf', 1760, 140, 'DRUK 3D NA ZAMÓWIENIE  ·  ZAJRZYJ DO ŚRODKA')
    print('ok')
