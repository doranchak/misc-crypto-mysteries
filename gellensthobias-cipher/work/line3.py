import sys, gallery
from PIL import Image, ImageDraw
P=sys.argv[1]
for ln in sys.argv[2].split(','):
    parts=[(240,820),(780,1380),(1340,1960)]
    ims=[]
    for x0,x1 in parts:
        im=gallery.crop(ln,x0,x1,1.55)
        d=ImageDraw.Draw(im)
        for xx in range(((x0+49)//50)*50, x1, 50):
            px=int((xx-x0+10)*1.55); d.line([(px,0),(px,10)],fill=(255,0,0),width=2); d.text((px+2,10),str(xx//10),fill=(255,0,0))
        ims.append(im)
    W=max(i.size[0] for i in ims); H=sum(i.size[1]+5 for i in ims)
    o=Image.new('RGB',(W,H),'white'); y=0
    for i in ims: o.paste(i,(0,y)); y+=i.size[1]+5
    o.save(f'{P}/R_{ln}.png')
print('ok')
