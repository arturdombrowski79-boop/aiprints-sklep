# Schemat stanowiska reprodukcji (widok z góry) -> public/img/hf/reprodukcja-obrazu-3.jpg
import math, sys
from PIL import Image, ImageDraw, ImageFont
W,H=1200,900; S=2
im=Image.new('RGB',(W*S,H*S),'#f6f4f0'); d=ImageDraw.Draw(im)
F=lambda w,s: ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s*S)
ink='#1a1a1a'; mute='#6b6b6b'; acc='#E85D24'; cy='#1aa0c8'
def P(x,y): return (x*S,y*S)
d.text(P(60,48),'Stanowisko reprodukcji – widok z góry',font=F('SemiBold',38),fill=ink)
d.text(P(60,100),'obraz 30×40 cm · aparat w osi środka · dwie lampy pod kątem 45° · polaryzacja krzyżowa',font=F('Regular',22),fill=mute)
# ściana + obraz
d.rectangle([P(80,200),P(1120,214)],fill='#d9d4cc')
cx=600; d.rectangle([P(cx-150,214),P(cx+150,236)],fill='#7a5a3a')
d.text(P(cx-118,244),'obraz 40 cm (sztaluga, pion)',font=F('Medium',20),fill=ink)
d.rectangle([P(cx+190,216),P(cx+235,232)],fill="#444"); d.text(P(cx+185,244),'wzornik',font=F('Regular',18),fill=mute)
# oś
d.line([P(cx,236),P(cx,760)],fill='#bbb',width=2*S)
# aparat
d.rounded_rectangle([P(cx-45,740),P(cx+45,800)],8*S,fill=ink); d.rectangle([P(cx-22,705),P(cx+22,740)],fill='#333')
d.text(P(cx-160,812),'Sony a7R V + obiektyw 90 mm makro (lub 50–70 mm)',font=F('Medium',20),fill=ink)
d.text(P(cx-130,840),'statyw · filtr polaryzacyjny CPL · wężyk / tethering',font=F('Regular',18),fill=mute)
d.text(P(cx+14,470),'ok. 1,5–2 m',font=F('SemiBold',22),fill=acc)
# lampy
for sgn in (-1,1):
    ang=math.radians(45); L=470
    lx=cx+sgn*L*math.sin(ang); ly=236+L*math.cos(ang)
    d.line([P(lx,ly),P(cx,236)],fill=acc,width=2*S)
    # softbox jako prostokąt prostopadły do kierunku
    dx,dy=(cx-lx)/L,(236-ly)/L; px,py=-dy,dx; w=70
    box=[(lx+px*w,ly+py*w),(lx-px*w,ly-py*w),(lx-px*w-dx*40,ly-py*w-dy*40),(lx+px*w-dx*40,ly+py*w-dy*40)]
    d.polygon([P(*b) for b in box],fill='#2b2b2b')
    d.line([P(*box[0]),P(*box[1])],fill='#fff',width=4*S)
    tx=lx-170 if sgn<0 else lx+20
    d.text(P(tx-(30 if sgn<0 else 0),ly+30),'lampa + softbox',font=F('SemiBold',20),fill=ink)
    d.text(P(tx-(30 if sgn<0 else 0),ly+56),'folia polaryzacyjna',font=F('Regular',18),fill=cy)
    d.text(P(tx-(30 if sgn<0 else 0),ly+80),'45° do obrazu',font=F('Regular',18),fill=acc)
# łuk 45
d.arc([P(cx-110,236-110),P(cx+110,236+110)],start=45,end=90,fill=acc,width=2*S)
d.arc([P(cx-110,236-110),P(cx+110,236+110)],start=90,end=135,fill=acc,width=2*S)
d.text(P(60,866),'AiPrints.pl – pracownia w Chorzowie · schemat poglądowy',font=F('Regular',16),fill=mute)
im.resize((W,H),Image.LANCZOS).save(sys.argv[1] if len(sys.argv)>1 else 'schemat.jpg',quality=90)
