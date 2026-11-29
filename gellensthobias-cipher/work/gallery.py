"""Crop word regions (line, x0, x1) from the original with slope correction and tile them."""
import sys, json
from PIL import Image, ImageDraw
SRC='/Users/doranchak/projects/github/misc-crypto-mysteries/gellensthobias-cipher/original.png'
img=Image.open(SRC)
def center(line):
    if line=='T1': return 590,0
    if line=='T2': return 825,0
    k=int(line[1:])-1
    return 1100+130*k, (0.0 if k<14 else 0.045)
def crop(line,x0,x1,scale=1.6):
    c,s=center(line); yc=int(c+s*((x0+x1)/2-300))
    im=img.crop((x0-10,yc-105,x1+10,yc+85))
    return im.resize((int(im.size[0]*scale),int(im.size[1]*scale)),Image.LANCZOS)
if __name__=='__main__':
    spec=json.loads(sys.argv[1]); out=sys.argv[2]
    tiles=[]
    for lab,line,x0,x1 in spec:
        t=crop(line,x0,x1); d=ImageDraw.Draw(t); d.text((3,3),lab,fill=(255,0,0)); tiles.append(t)
    W=max(t.size[0] for t in tiles); H=sum(t.size[1]+4 for t in tiles)
    sh=Image.new('RGB',(W,H),'white'); y=0
    for t in tiles: sh.paste(t,(0,y)); y+=t.size[1]+4
    sh.save(out); print(sh.size)
