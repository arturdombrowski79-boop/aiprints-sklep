import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv=['x']; from reel import *
def card(main, pols, out, badge='4K HDR'):
    b = Image.new('RGBA', (1200, 900)); g = bg(3, 0).resize((1200, 900 * 1920 // 1080)).crop((0, 300, 1200, 1200)); b.alpha_composite(g)
    d = ImageDraw.Draw(b); tw, th = 900, 506; x0, y0 = 150, 150
    d.rounded_rectangle((x0 - 16, y0 - 16, x0 + tw + 16, y0 + th + 16), 24, fill=(8, 8, 8))
    scr = cover(IM[main], tw, th).convert('RGBA'); scr.putalpha(rmask(tw, th, 10)); b.alpha_composite(scr, (x0, y0)); d = ImageDraw.Draw(b)
    d.rectangle((560, y0 + th + 16, 640, y0 + th + 60), fill=(8, 8, 8)); d.rounded_rectangle((470, y0 + th + 58, 730, y0 + th + 74), 8, fill=(8, 8, 8))
    d.rounded_rectangle((x0 + 22, y0 + 22, x0 + 190, y0 + 72), 12, fill=(0, 0, 0, 160)); d.text((x0 + 106, y0 + 47), badge, font=F('Bold', 28), fill=(255, 255, 255), anchor='mm')
    for i, (n, x, y, r) in enumerate(pols):
        pol = Image.new('RGB', (230, 300), (255, 255, 255)); pol.paste(cover(IM[n], 210, 230), (10, 10))
        paste_card(b, pol, x, y, 230, 300, 4, rot=r)
    # pinezka trasy
    d = ImageDraw.Draw(b); d.rounded_rectangle((820, 770, 1150, 840), 35, fill=(255, 255, 255)); d.ellipse((838, 788, 872, 822), fill=ACC); d.text((890, 805), 'mapa trasy z GPS', font=F('SemiBold', 30), fill=INK, anchor='lm')
    b.convert('RGB').save(out, quality=90)
card('grimaud', [('wenecja', 40, 520, -7), ('burano', 230, 560, 5)], 'montaz-filmu-1.jpg')
card('dubaj', [('jacht', 40, 520, -6), ('tropez_noc', 230, 560, 6)], 'montaz-filmu-2.jpg')
