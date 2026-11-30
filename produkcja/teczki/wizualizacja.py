import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
src,out_path=sys.argv[1],sys.argv[2]
im=Image.open(src).convert('RGB'); k=im.width/521
def crop(x0,x1,y0,y1): return im.crop((round(x0*k),round((364-y1)*k),round(x1*k),round((364-y0)*k)))
front=crop(299.4,514.3,50.6,353.6); back=crop(79.2,294.2,50.6,353.6)
wing=ImageOps.expand(crop(6.3,74.5,96,353.6),2,(190,190,190)); pocket=ImageOps.expand(crop(81.3,292.7,7.5,46).rotate(180),2,(190,190,190))
pw,ph=front.size
inside=Image.new('RGB',(pw*2+round(2*k),ph),(250,249,246))
d=ImageDraw.Draw(inside); d.line([(pw+k,0),(pw+k,ph)],fill=(215,212,205),width=3)
R=pw+round(2*k)
inside.paste(pocket,(R+round(1.5*k),ph-pocket.height))
inside.paste(wing,(inside.width-wing.width-round(1*k),ph-pocket.height-wing.height+round(4*k)))
S=0.32
def sc(i): return i.resize((round(i.width*S),round(i.height*S)),Image.LANCZOS)
f,b,ins=[ImageOps.expand(sc(x),1,(200,200,200)) for x in (front,back,inside)]
pad=40; lab=50
W=f.width+b.width+ins.width+pad*4; H=f.height+pad*2+lab
out=Image.new('RGB',(W,H),(225,223,218)); dr=ImageDraw.Draw(out)
font=ImageFont.truetype('/tmp/teczka/fonts/it-semi.ttf',22)
x=pad
for img,t in [(f,'Przód'),(b,'Tył'),(ins,'Środek – kieszeń i skrzydełko z wizytówką')]:
    sh=Image.new('RGB',img.size,(195,192,185)); out.paste(sh,(x+6,lab+pad+6)); out.paste(img,(x,lab+pad))
    dr.text((x,pad-5),t,font=font,fill=(40,40,40)); x+=img.width+pad
out.save(out_path,quality=90)
