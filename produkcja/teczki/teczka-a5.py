#!/usr/bin/env python3
"""Teczka A5 AiPrints.pl wg szablonu printnet „Teczka A5” (375x304 mm, koperta z klapką).
Układ (mm, początek w lewym dolnym rogu): przód = klapa x 218–373, tył = środek x 56–211, grzbiety 211–218,
klapki: lewa x 2–49 (czyta się normalnie), górna y 266–302 i dolna y 2–38 (obrót 180°), y paneli 44.5–259.5."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib; gen = importlib.import_module("teczka-a4")
globals().update({k: v for k, v in vars(gen).items() if not k.startswith("__")})
TPL = '/mnt/user-data/uploads/AiPrints_Reklamy/Printnet/Teczka A5.pdf'
W5, H5 = 375.0, 304.0
k = 0.72  # skala elementów względem A4
A4_TRAIL = [(372, 300, 3.2), (382, 306, 4), (391, 300, 3), (398, 312, 5), (410, 306, 4), (418, 320, 6.5),
            (432, 312, 5), (441, 328, 8), (456, 320, 6), (466, 336, 10), (484, 328, 8), (494, 345, 13), (512, 338, 11), (510, 356, 15)]

def rot180(c, x0, x1, y0, y1):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    c.translate(cx*mm, cy*mm); c.rotate(180); c.translate(-cx*mm, -cy*mm)

def build5(out, preview=False):
    c = canvas.Canvas(out, pagesize=(W5*mm, H5*mm))
    c.setTitle('Teczka A5 AiPrints.pl'); c.setAuthor('AiPrints.pl')
    import clip5; c.saveState(); clip5.clip_blue(c)   # nadruk tylko do niebieskiej linii szablonu (printnet)
    c.setFillColorCMYK(*gen.BLACK); c.rect(0, 0, W5*mm, H5*mm, fill=1, stroke=0)
    stripe(c, 58, 56, W5, h=2.0, gap=0.7)

    # ===== PRZÓD (klapa) x 218–373 =====
    FX = 232; LT = 238; LW = 108
    logo_box(c, FX, LT, LW)
    sx = FX + (280 - LX0) * (LW / (LX1 - LX0)) + 16 * k
    trail(c, [(sx + (x - 372) * k, LT - 18 * k + (y - 300) * k, s * k) for x, y, s in A4_TRAIL])
    text(c, 'Twoje zdjęcie, imię, logo —', FX, 170, 'IS', 21)
    text(c, 'w krysztale, na drewnie,', FX, 161.5, 'IS', 21, gen.GREY)
    text(c, 'na papierze, na ścianie.', FX, 153, 'IS', 21, gen.GREY)
    text(c, 'PREZENTY PERSONALIZOWANE · DRUK · GRAWER · FINE ART', FX, 76, 'ITs', 6.6, gen.WHITE, track=0.8)
    text(c, 'Pracownia w Chorzowie', FX, 50, 'IT', 7.5, gen.GREY)
    text(c, 'aiprints.pl', 373 - 16, 50, 'ITs', 7.5, gen.WHITE, anchor='r')

    # ===== TYŁ (środek) x 56–211 =====
    BX = 70
    logo_box(c, BX, 246, 46)
    lsx = BX + (280 - LX0) * (46 / (LX1 - LX0))
    trail(c, [(lsx + 16, 245, 1.8), (lsx + 21, 248, 2.2), (lsx + 25.5, 244.5, 1.8), (lsx + 30.5, 250, 2.6)])
    text(c, 'Pracownia personalizacji i druku w Chorzowie.', BX, 222, 'IS', 12.5, gen.GREY)
    qs = 24
    qr(c, REVIEW, BX, 120, qs, pad=2)
    tx = BX + qs + 6
    text(c, 'Zadowolony z zamówienia?', tx, 138.5, 'IS', 15)
    text(c, 'Zeskanuj kod i zostaw opinię w Google.', tx, 131.5, 'IT', 7.6, gen.GREY)
    text(c, 'Każda opinia pomaga małej pracowni.', tx, 127, 'IT', 7.6, gen.GREY)
    text(c, '★★★★★', tx, 121, 'IT', 9, M_ if gen.LIGHT else Y_, track=1.2)
    y0 = 102; lh = 5.2
    text(c, 'AiPrints.pl', BX, y0, 'ITs', 8.6)
    for i, (k_, t_, f_) in enumerate([('pin', 'ul. Okrężna 98B, 41-500 Chorzów', 'IT'), ('tel', '609 040 274', 'ITs'),
                                       ('mail', 'kontakt@aiprints.pl', 'IT'), ('www', 'aiprints.pl', 'ITs')]):
        gen.icon(c, k_, BX, y0 - (i + 1) * lh - 0.3, 2.5, gen.WHITE)
        text(c, t_, BX + 4.3, y0 - (i + 1) * lh, f_, 8.2, gen.WHITE if f_ == 'ITs' else gen.GREY)
    text(c, 'Obserwuj nas', BX, 72.4, 'IT', 7.6, gen.GREY)
    socials(c, BX + 20, 70.8, 4.4, fs=8.4)

    # ===== LEWA KLAPKA x 2–49 (środek zajmują nacięcia na wizytówkę i język) =====
    LX = 8
    text(c, 'Masz pytanie?', LX, 246, 'IS', 12.5)
    gen.icon(c, 'tel', LX, 238.7, 2.5, gen.WHITE); text(c, '609 040 274', LX + 4.2, 239, 'ITs', 8.4)
    gen.icon(c, 'mail', LX, 233.8, 2.2, gen.WHITE); text(c, 'kontakt@aiprints.pl', LX + 4.2, 234, 'IT', 7, gen.GREY)
    qr(c, SHOP, LX, 64, 20, pad=1.5)
    text(c, 'Zamów ponownie', LX, 58.5, 'IT', 7, gen.GREY)
    text(c, 'aiprints.pl', LX + 21.5, 58.5, 'ITs', 7)

    # ===== GÓRNA KLAPKA y 266–302 (obrót 180°, treść nad nacięciami: szablon y 287–299) =====
    c.saveState(); rot180(c, 56.5, 210.5, 266, 302)
    text(c, 'Dziękujemy za zamówienie!', 133.5, 271.5, 'IS', 19, gen.WHITE, anchor='c')
    c.restoreState()
    # ===== DOLNA KLAPKA y 2–38 (obrót 180°, szablon y 5–17) =====
    c.saveState(); rot180(c, 56.5, 210.5, 2, 38)
    text(c, 'prezenty ze zdjęciem i grawerem · kryształy 3D · odbitki i powiększenia · sesje zdjęciowe', 133.5, 31.6, 'IT', 6.6, gen.GREY, anchor='c')
    text(c, 'fine art · kubki i koszulki z nadrukiem · druk 3D · plakaty, banery, fototapety', 133.5, 28.1, 'IT', 6.6, gen.GREY, anchor='c')
    text(c, 'szyldy i oznakowanie · ulotki i wizytówki · grafiki dla szkół i przedszkoli', 133.5, 24.6, 'IT', 6.6, gen.GREY, anchor='c')
    c.restoreState()

    if preview: template_lines(c, TPL)
    c.showPage(); c.save()

sfx = '-jasna' if gen.LIGHT else ''
build5(f'/tmp/teczka/teczka-A5{sfx}-raw.pdf')
build5(f'/tmp/teczka/teczka-A5{sfx}-podglad-raw.pdf', preview=True)
print('ok')
