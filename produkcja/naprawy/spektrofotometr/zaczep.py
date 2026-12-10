"""Zaczep (snap hook) obudowy czujnika koloru HP Latex (B4H70-67106) – model parametryczny.
Uruchom:  pip install cadquery numpy-stl matplotlib ; python3 zaczep.py
Wszystkie wymiary w mm. Wartości oznaczone [ZMIERZ] są SZACOWANE ze zdjęć – zmierz suwmiarką i popraw.

Wariant A  "nakladka": U-kształtna nakładka nasuwana na krawędź ścianki obudowy w miejscu złamania
           (wklejana epoksydem), z nowym sprężystym ramieniem i haczykiem.
Wariant C  "kopia" (od 10.12, z bliskich zdjęć odłamka IMG_5422–5424): odtworzenie całego odłamanego elementu –
           klocek-podstawa ze stopniem (wcięciem) z boku + dwa rozchylone ramiona (widełki, jedno proste, drugie
           wygięte łukiem). Oba ramiona w odłamku są ułamane na końcach, więc długość i kształt końcówek to ZGADYWANIE
           – trzeba zmierzyć gniazdo w karetce albo ramiona po drugiej stronie obudowy (te całe).
Wariant B  "szyna":    płaska szyna-łatka do wklejenia od wewnątrz/z boku przy przyklejaniu ORYGINALNEGO odłamka.
"""
import cadquery as cq

P = dict(
    # --- ścianka obudowy, na którą nasuwamy nakładkę ---
    sciana_grubosc   = 2.0,   # [ZMIERZ] grubość ścianki obudowy przy złamaniu
    luz              = 0.25,  # luz na klej (0.2–0.3 dla PETG/ASA)
    dl_nakladki      = 14.0,  # [ZMIERZ] długość krawędzi, na której jest miejsce na nakładkę
    glebokosc        = 8.0,   # jak głęboko nakładka obejmuje ściankę
    szczeka          = 1.6,   # grubość szczęk nakładki
    # --- ramię sprężyste ---
    ramie_szer       = 5.0,   # [ZMIERZ] szerokość ramienia oryginału
    ramie_grub       = 1.8,   # [ZMIERZ] grubość ramienia
    ramie_dl         = 12.0,  # [ZMIERZ] wysokość ramienia od krawędzi obudowy do czubka haczyka
    ramie_offset     = 0.0,   # przesunięcie ramienia wzdłuż krawędzi od środka
    # --- haczyk ---
    hak_wysunięcie   = 1.2,   # [ZMIERZ] o ile haczyk wystaje poza ramię (zaczep)
    hak_wys          = 2.5,   # [ZMIERZ] wysokość haczyka
    hak_strona       = 1,     # 1 = haczyk na zewnątrz, -1 = do środka obudowy
    # --- kopia odłamka (wariant C) ---
    k_dl             = 12.0,  # [ZMIERZ] długość klocka-podstawy
    k_szer           = 8.0,   # [ZMIERZ] szerokość klocka (w głąb, prostopadle do ramion)
    k_wys            = 5.0,   # [ZMIERZ] wysokość klocka
    k_stopien_dl     = 3.0,   # [ZMIERZ] długość wcięcia (stopnia) z boku klocka
    k_stopien_wys    = 2.5,   # [ZMIERZ] głębokość wcięcia od góry
    r_szer           = 6.0,   # [ZMIERZ] szerokość ramion widełek
    r_grub           = 1.5,   # [ZMIERZ] grubość ramion
    r_dl             = 14.0,  # [ZMIERZ] długość ramion (oryginał dłuższy niż odłamek – końce ułamane!)
    r_kat            = 25.0,  # [ZMIERZ] odchylenie każdego ramienia od pionu (st.) – kąt widełek = 2×
    r_rozstaw        = 3.0,   # [ZMIERZ] odstęp nasad ramion na klocku
    r_luk            = 1.5,   # [ZMIERZ] ugięcie (strzałka) łuku drugiego ramienia
    r_hak            = 0.8,   # wywinięcie końcówek na zewnątrz (0 = proste końce)
    # --- szyna (wariant B) ---
    szyna_dl         = 18.0,
    szyna_szer       = 8.0,
    szyna_grub       = 1.2,
)

def nakladka(p=P):
    t, g, L, d, s = p['sciana_grubosc']+2*p['luz'], p['glebokosc'], p['dl_nakladki'], p['glebokosc'], p['szczeka']
    W = t + 2*s
    # korpus U: oś X wzdłuż krawędzi, Y w poprzek ścianki, Z w górę (krawędź ścianki na Z=0)
    body = cq.Workplane('XY').box(L, W, d+s, centered=(True, True, False)).translate((0, 0, -d))
    slot = cq.Workplane('XY').box(L+2, t, d, centered=(True, True, False)).translate((0, 0, -d))
    body = body.cut(slot)
    # ramię wyrasta z grzbietu U
    rw, rg, rl = p['ramie_szer'], p['ramie_grub'], p['ramie_dl']
    arm = cq.Workplane('XY').box(rw, rg, rl, centered=(True, True, False)).translate((p['ramie_offset'], 0, s))
    # haczyk: klin z płaską powierzchnią zaczepu od dołu i skosem prowadzącym od góry
    hs, hw, hh = p['hak_strona'], p['hak_wysunięcie'], p['hak_wys']
    y0 = hs*rg/2
    pts = [(y0, 0), (y0+hs*hw, 0), (y0, hh)]
    hook = (cq.Workplane('YZ').polyline(pts).close().extrude(rw/2, both=True)
            .translate((p['ramie_offset'], 0, s+rl-hh)))
    # zaokrąglenie u nasady ramienia (mniej pęka)
    fillet = (cq.Workplane('XY').box(rw, rg+2.4, 1.2, centered=(True, True, False))
              .translate((p['ramie_offset'], 0, s)))
    part = body.union(arm).union(hook).union(fillet)
    return part

def _ramie(x0, z0, kier, dl, t, luk, hak, n=24):
    """Wielokąt ramienia: oś = łuk (strzałka luk), grubość t; kier = wektor kierunku (dx, dz)."""
    import math
    dx, dz = kier; nx, nz = -dz, dx
    osie = []
    for i in range(n+1):
        u = i/n
        b = 4*luk*u*(1-u)                       # odchylenie łuku
        w = hak*max(0, (u-0.85)/0.15)**2        # wywinięcie końcówki
        osie.append((x0+dx*dl*u+nx*(b+w), z0+dz*dl*u+nz*(b+w)))
    L = [(x-nx*t/2, z-nz*t/2) for x, z in osie]
    R = [(x+nx*t/2, z+nz*t/2) for x, z in osie][::-1]
    return L+R

def kopia(p=P):
    import math
    Lb, Wb, Hb = p['k_dl'], p['k_szer'], p['k_wys']
    sd, sh = p['k_stopien_dl'], p['k_stopien_wys']
    # profil klocka w płaszczyźnie XZ, wcięcie w prawym górnym rogu
    prof = [(-Lb/2, 0), (Lb/2, 0), (Lb/2, Hb-sh), (Lb/2-sd, Hb-sh), (Lb/2-sd, Hb), (-Lb/2, Hb)]
    part = cq.Workplane('XZ').polyline(prof).close().extrude(Wb/2, both=True)
    a = math.radians(p['r_kat']); t, dl = p['r_grub'], p['r_dl']
    xL, xR = -p['r_rozstaw']/2, p['r_rozstaw']/2
    # łącznik (mostek) między nasadami
    most = cq.Workplane('XZ').polyline([(xL-t/2, Hb-0.5), (xR+t/2, Hb-0.5), (xR+t/2, Hb+1.5), (xL-t/2, Hb+1.5)]).close()
    part = part.union(most.extrude(p['r_szer']/2, both=True))
    lewe = _ramie(xL, Hb+1.0, (-math.sin(a), math.cos(a)), dl, t, 0.0, -p['r_hak'])
    prawe = _ramie(xR, Hb+1.0, (math.sin(a), math.cos(a)), dl, t, -p['r_luk'], -p['r_hak'])
    for pts in (lewe, prawe):
        part = part.union(cq.Workplane('XZ').polyline(pts).close().extrude(p['r_szer']/2, both=True))
    return part

def szyna(p=P):
    L, W, T = p['szyna_dl'], p['szyna_szer'], p['szyna_grub']
    s = cq.Workplane('XY').box(L, W, T, centered=(True, True, False)).edges('|Z').fillet(1.5)
    # rowki na klej (lepsza przyczepność)
    for x in (-L/4, 0, L/4):
        s = s.cut(cq.Workplane('XY').box(0.8, W-2, 0.4, centered=(True, True, False)).translate((x, 0, 0)))
    return s

if __name__ == '__main__':
    for name, fn in (('zaczep-A-nakladka', nakladka), ('zaczep-B-szyna', szyna), ('zaczep-C-kopia', kopia)):
        m = fn()
        cq.exporters.export(m, f'{name}.stl', tolerance=0.02, angularTolerance=0.1)
        cq.exporters.export(m, f'{name}.step')
        bb = m.val().BoundingBox()
        print(name, f'{bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm')
