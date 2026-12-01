import subprocess, sys
from PIL import Image, ImageFilter, ImageEnhance
O = '/tmp/szyld/out/'
BASE = '/mnt/user-data/uploads/eeff568b-image.jpg'

def ras(pdf, w, h, transp=False):
    args = ['pdftocairo', '-png', '-singlefile', '-r', '30'] + (['-transp'] if transp else []) + [O + pdf, '/tmp/szyld/r']
    subprocess.run(args, check=True)
    im = Image.open('/tmp/szyld/r.png').convert('RGBA')
    return im.resize((w, h), Image.LANCZOS)

def paste_glass(bg, pdf, box, alpha=0.93):
    x0, y0, x1, y1 = box
    im = ras(pdf, x1 - x0, y1 - y0)
    a = Image.new('L', im.size, int(255 * alpha))
    im.putalpha(a)
    bg.alpha_composite(im, (x0, y0))

def build(variant, out):
    bg = Image.open(BASE).convert('RGBA')
    # szyld
    x0, y0, x1, y1 = 1104, 832, 1368, 992
    if variant == 'kaseton':
        sh = Image.new('RGBA', bg.size, (0, 0, 0, 0))
        blk = Image.new('RGBA', (x1 - x0 + 8, y1 - y0 + 8), (0, 0, 0, 110))
        sh.alpha_composite(blk, (x0 + 4, y0 + 6)); sh = sh.filter(ImageFilter.GaussianBlur(6))
        bg.alpha_composite(sh)
        face = ras('szyld-kaseton.pdf', x1 - x0, y1 - y0)
        bg.alpha_composite(face, (x0, y0))
        # boczna ścianka kasetonu (8 cm)
        side = Image.new('RGBA', (x1 - x0, 5), (35, 35, 38, 255)); bg.alpha_composite(side, (x0 + 3, y1))
    else:
        board = Image.new('RGBA', (x1 - x0, y1 - y0), (255, 255, 255, 22))
        edge = Image.new('RGBA', (x1 - x0, y1 - y0), (0, 0, 0, 0))
        from PIL import ImageDraw
        d = ImageDraw.Draw(edge); d.rectangle([0, 0, x1 - x0 - 1, y1 - y0 - 1], outline=(255, 255, 255, 170), width=2)
        for (px, py) in [(10, 10), (x1 - x0 - 11, 10), (10, y1 - y0 - 11), (x1 - x0 - 11, y1 - y0 - 11)]:
            d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(190, 190, 195, 255), outline=(120, 120, 125, 255))
        letters = ras('szyld-akryl.pdf', x1 - x0, y1 - y0, transp=True)
        shadow = Image.new('RGBA', letters.size, (0, 0, 0, 0))
        sa = letters.split()[3].point(lambda v: int(v * 0.35))
        shadow.putalpha(sa); shadow = shadow.filter(ImageFilter.GaussianBlur(2))
        sh2 = Image.new('RGBA', bg.size, (0, 0, 0, 0)); sh2.alpha_composite(shadow, (x0 + 4, y0 + 5))
        bsh = Image.new('RGBA', bg.size, (0, 0, 0, 0)); bsh.alpha_composite(Image.new('RGBA', (x1 - x0, y1 - y0), (0, 0, 0, 22)), (x0 + 5, y0 + 7))
        bg.alpha_composite(bsh.filter(ImageFilter.GaussianBlur(5)))
        bg.alpha_composite(board, (x0, y0)); bg.alpha_composite(sh2); bg.alpha_composite(letters, (x0, y0)); bg.alpha_composite(edge, (x0, y0))
    # drzwi i naświetla (folia OWV)
    paste_glass(bg, 'drzwi-lewe.pdf', (620, 939, 752, 1231))
    paste_glass(bg, 'drzwi-srodek.pdf', (918, 936, 1052, 1229))
    paste_glass(bg, 'drzwi-prawe.pdf', (1415, 936, 1543, 1231))
    paste_glass(bg, 'naswietle-lewe.pdf', (604, 811, 772, 901), 0.9)
    paste_glass(bg, 'naswietle-srodek.pdf', (902, 811, 1069, 896), 0.9)
    paste_glass(bg, 'naswietle-prawe.pdf', (1400, 813, 1557, 901), 0.9)
    paste_glass(bg, 'pasek-okno-1.pdf', (1612, 816, 1877, 838), 0.95)
    paste_glass(bg, 'pasek-okno-2.pdf', (1907, 816, 2177, 838), 0.95)
    bg = bg.convert('RGB')
    bg.crop((380, 560, 2300, 1330)).save(out, quality=90)
    bg.save(out.replace('.jpg', '-cale.jpg'), quality=88)

build(sys.argv[1], sys.argv[2])
