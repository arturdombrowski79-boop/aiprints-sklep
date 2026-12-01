"""Przygotowanie zdjęć do drzwi: kadr do pola zdjęcia (ze spadem), skalowanie do DPI, CMYK FOGRA39, JPEG."""
import sys
from PIL import Image, ImageCms
Image.MAX_IMAGE_PIXELS = None
DPI = 250
src, out, w_mm, h_mm = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
fy = float(sys.argv[5]) if len(sys.argv) > 5 else 0.5
im = Image.open(src).convert('RGB')
W, H = im.size
ar = w_mm / h_mm
if W / H > ar:
    cw, ch = int(H * ar), H
else:
    cw, ch = W, int(W / ar)
x0 = (W - cw) // 2; y0 = int((H - ch) * fy)
im = im.crop((x0, y0, x0 + cw, y0 + ch))
tw, th = round(w_mm / 25.4 * DPI), round(h_mm / 25.4 * DPI)
im = im.resize((tw, th), Image.LANCZOS)
t = ImageCms.buildTransform(ImageCms.createProfile('sRGB'),
                            ImageCms.getOpenProfile('/usr/share/texlive/texmf-dist/tex/generic/colorprofiles/FOGRA39L_coated.icc'),
                            'RGB', 'CMYK', renderingIntent=0)
ImageCms.applyTransform(im, t).save(out, quality=92, dpi=(DPI, DPI))
print(out, (tw, th), 'skala', round(tw / cw, 2))
