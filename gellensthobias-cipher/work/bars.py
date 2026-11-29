"""Find short horizontal bar strokes (over/underlines) and crop their neighbourhoods."""
import numpy as np, sys
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
SRC='/Users/doranchak/projects/github/misc-crypto-mysteries/gellensthobias-cipher/original.png'
OUT=sys.argv[1]
rgb=np.array(Image.open(SRC).convert('RGB')).astype(float)
g=rgb.min(axis=2); bl=rgb[...,2]-rgb[...,0]
bg=ndi.uniform_filter(g,81)
ink=(g<bg*0.78)&(bl<12)
ink=ndi.binary_opening(ink,np.ones((3,3)))
lab,n=ndi.label(ink,np.ones((3,3)))
res=[]
for i,sl in enumerate(ndi.find_objects(lab)):
    h=sl[0].stop-sl[0].start; w=sl[1].stop-sl[1].start
    area=(lab[sl]==i+1).sum()
    if 35<=w<=140 and h<=26 and area>150 and 420<sl[0].start<3950 and 240<sl[1].start<1960:
        res.append((sl[0].start,sl[1].start,w,h))
res.sort()
print(len(res))
img=Image.open(SRC)
tiles=[]
for k,(y,x,w,h) in enumerate(res):
    cx=x+w//2
    c=img.crop((cx-130,y-110,cx+130,y+130)).resize((390,360))
    d=ImageDraw.Draw(c); d.text((4,4),f'{k} ({x},{y})',fill=(255,0,0))
    tiles.append(c); print(k,x,y,w,h)
cols=5
rows=(len(tiles)+cols-1)//cols
sheet=Image.new('RGB',(cols*390,rows*360),'white')
for k,t in enumerate(tiles): sheet.paste(t,((k%cols)*390,(k//cols)*360))
sheet.save(f'{OUT}/bars.png'); print(sheet.size)
