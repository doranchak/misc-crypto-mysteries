# Build a labeled comparison sheet of glyph crops. Spec file lines: label|img|line|x0|x1
import sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np
base='/Users/doranchak/projects/github/misc-crypto-mysteries/friend-journal-ligature-script/'
L={'8att':('8attcdwd157i1',[(11,41),(71,95),(120,150),(179,205),(229,259),(284,313),(338,368),(392,422),(447,476),(506,531),(556,581)]),
   'kvc6':('kvc6qjwd157i1',[(10,45),(81,109),(139,174),(203,238),(267,303),(332,367),(401,440),(452,496),(525,560)])}
spec=[l.strip().split('|') for l in open(sys.argv[1]) if l.strip() and not l.startswith('#')]
# a line '---' forces a new row
out=sys.argv[2]; Z=int(sys.argv[3]) if len(sys.argv)>3 else 6
cache={}
fnt=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',14)
tiles=[]
for row in spec:
    if row==['---']:
        tiles.append(None); continue
    lab,img,li,x0,x1=row
    n,ls=L[img]
    if n not in cache:
        cache[n]=np.array(Image.open(base+'results/'+n+'_strip.png').convert('L')).astype(float)
        if n.startswith('kvc6'): cache[n][440:488,119:127]=255
    A=cache[n]; y0,y1=ls[int(li)-1]
    # normalize line height: 40 px window ending at line bottom+3
    yb=y1+3; ya=yb-40
    E=np.clip((A-100)/(240-100),0,1)*255
    im=Image.fromarray(E.astype(np.uint8)).crop((int(x0),ya,int(x1),yb))
    im=im.resize((im.size[0]*Z,im.size[1]*Z),Image.BICUBIC)
    t=Image.new('L',(max(im.size[0],90),im.size[1]+18),255); t.paste(im,(0,18))
    ImageDraw.Draw(t).text((2,1),lab,font=fnt,fill=0)
    tiles.append(t)
W=1500; x=y=0; rowh=0; pos=[]
for t in tiles:
    if t is None:
        x=0; y+=rowh+8; rowh=0; pos.append(None); continue
    if x+t.size[0]>W: x=0; y+=rowh+8; rowh=0
    pos.append((x,y)); x+=t.size[0]+8; rowh=max(rowh,t.size[1])
sheet=Image.new('L',(W,y+rowh),200)
for t,p in zip(tiles,pos):
    if t is not None: sheet.paste(t,p)
sheet.save(out)
