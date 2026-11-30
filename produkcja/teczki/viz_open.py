from PIL import Image, ImageDraw, ImageFont, ImageOps
import glob
f=ImageFont.truetype('/tmp/teczka/fonts/it-semi.ttf',30)
def g(p): return sorted(glob.glob(p))[0]
def a4open(sfx):
    o=Image.open(g(f'/tmp/teczka/o4{sfx}-*.png')).convert('RGB'); i=Image.open(g(f'/tmp/teczka/i4{sfx}-*.png')).convert('RGB'); k=o.width/521
    cr=lambda im,x0,x1,y0,y1: im.crop((round(x0*k),round((364-y1)*k),round(x1*k),round((364-y0)*k)))
    L=cr(i,6.7,221.6,50.6,353.6); R=cr(i,226.9,441.8,50.6,353.6)
    wing=ImageOps.expand(cr(o,6.3,74.5,96,353.6),2,(150,150,150)); pocket=ImageOps.expand(cr(o,81.3,292.7,7.5,46).rotate(180),2,(150,150,150))
    R.paste(pocket,(round(1.5*k),R.height-pocket.height)); R.paste(wing,(R.width-wing.width-round(1*k),R.height-pocket.height-wing.height+round(4*k)))
    out=Image.new('RGB',(L.width+R.width+round(2*k),L.height),(120,120,120)); out.paste(L,(0,0)); out.paste(R,(L.width+round(2*k),0)); return out
def a5open(sfx):
    i=Image.open(g(f'/tmp/teczka/i5{sfx}-*.png')).convert('RGB'); k=i.width/375
    cr=lambda x0,x1,y0,y1: i.crop((round(x0*k),round((304-y1)*k),round(x1*k),round((304-y0)*k)))
    L=cr(2,157,44.5,259.5); C=cr(164,319,44.5,259.5)
    out=Image.new('RGB',(L.width+C.width+round(7*k),L.height),(120,120,120)); out.paste(L,(0,0)); out.paste(C,(L.width+round(7*k),0)); return out
rows=[]
for name,s in [('A – czarna teczka, jasny środek',''),('B – jasna teczka, czarny środek','-jasna')]:
    a=a4open(s); b=a5open(s); S=0.3
    a=a.resize((round(a.width*S),round(a.height*S))); b=b.resize((round(b.width*S*0.85),round(b.height*S*0.85)))
    row=Image.new('RGB',(a.width+b.width+120,a.height+90),(225,223,218)); d=ImageDraw.Draw(row)
    d.text((40,15),name+' · A4 (usługi) otwarta',font=f,fill=(30,30,30)); row.paste(a,(40,70))
    d.text((a.width+80,15),'A5 (fine art) otwarta',font=f,fill=(30,30,30)); row.paste(b,(a.width+80,70)); rows.append(row)
W=max(r.width for r in rows); out=Image.new('RGB',(W,sum(r.height for r in rows)),(225,223,218)); y=0
for r in rows: out.paste(r,(0,y)); y+=r.height
out.save('/mnt/user-data/outputs/Teczki - srodek (druk dwustronny).jpg',quality=86)
