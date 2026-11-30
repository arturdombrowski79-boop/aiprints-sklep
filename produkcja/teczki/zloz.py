"""Składa PDF dwustronny: str. 1 = zewnątrz, str. 2 = środek; + podglądy z liniami szablonu."""
import fitz, subprocess, sys
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
T4 = '/mnt/user-data/uploads/AiPrints_Reklamy/Printnet/Szablon teczki A4 dwustronnej 5mm.pdf'
T5 = '/mnt/user-data/uploads/AiPrints_Reklamy/Printnet/Teczka A5.pdf'
COLS = {(1.0,0.0,0.0):(0.84,0.16,0.16),(1.0,1.0,0.0):(1,0.9,0),(0.0,0.59,0.25):(0.1,0.8,0.4),(0.0,0.62,0.89):(0.2,0.7,1),
        (0.93,0.11,0.14):(0.84,0.16,0.16),(1.0,0.95,0.0):(1,0.9,0),(0.0,0.65,0.32):(0.1,0.8,0.4),(0.0,0.68,0.94):(0.2,0.7,1)}
def overlay(path, src, page, mirror, W, H):
    c = canvas.Canvas(path, pagesize=(W*mm, H*mm))
    if mirror: c.translate(W*mm, 0); c.scale(-1, 1)
    p = fitz.open(src)[page]; Hp = p.rect.height
    for dr in p.get_drawings():
        col = dr.get('color')
        if not col: continue
        k = tuple(round(v, 2) for v in col)
        if k not in COLS: continue
        c.setStrokeColorRGB(*COLS[k]); c.setLineWidth(0.6)
        pp = c.beginPath(); first = True
        for it in dr['items']:
            pts = [x for x in it[1:] if hasattr(x, 'x')]
            if first: pp.moveTo(pts[0].x, Hp - pts[0].y); first = False
            if it[0] == 'l': pp.lineTo(pts[1].x, Hp - pts[1].y)
            elif it[0] == 'c': pp.curveTo(pts[1].x, Hp-pts[1].y, pts[2].x, Hp-pts[2].y, pts[3].x, Hp-pts[3].y)
        c.drawPath(pp, stroke=1, fill=0)
    c.showPage(); c.save()
def merge(out, pages):
    d = fitz.open()
    for f in pages: d.insert_pdf(fitz.open(f))
    d.save(out)
def stamp(base, over, out):
    d = fitz.open(base); o = fitz.open(over)
    d[0].show_pdf_page(d[0].rect, o, 0); d.save(out)
def gs(i, o):
    subprocess.run(['gs','-q','-dNOPAUSE','-dBATCH','-dSAFER','-sDEVICE=pdfwrite','-dNoOutputFonts',
                    '-sColorConversionStrategy=LeaveColorUnchanged','-o',o,i], check=True)
overlay('/tmp/teczka/ov4.pdf', T4, 1, False, 521, 364)
overlay('/tmp/teczka/ov5.pdf', T5, 0, True, 375, 304)
for fmt, ov in [('A4','ov4'), ('A5','ov5')]:
    for sfx in ['', '-jasna']:
        merge(f'/tmp/teczka/d-{fmt}{sfx}-raw.pdf', [f'/tmp/teczka/teczka-{fmt}{sfx}-raw.pdf', f'/tmp/teczka/srodek-{fmt}{sfx}-raw.pdf'])
        gs(f'/tmp/teczka/d-{fmt}{sfx}-raw.pdf', f'/tmp/teczka/teczka-{fmt}{sfx}-dwustronna.pdf')
        stamp(f'/tmp/teczka/srodek-{fmt}{sfx}-raw.pdf', f'/tmp/teczka/{ov}.pdf', f'/tmp/teczka/srodek-{fmt}{sfx}-podglad.pdf')
print('ok')
