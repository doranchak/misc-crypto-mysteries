"""Grid-suppressed, contrast-normalized line strips (one per text line) for transcription."""
import numpy as np, sys
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
SRC='/Users/doranchak/projects/github/misc-crypto-mysteries/gellensthobias-cipher/original.png'
OUT=sys.argv[1]
rgb=np.array(Image.open(SRC).convert('RGB')).astype(float)
g=rgb.min(axis=2); bl=rgb[...,2]-rgb[...,0]
bg=ndi.uniform_filter(g,81)
r=np.clip(g/bg,0,1.2)
# grid lines: bluish; push them to white
r[bl>10]=np.maximum(r[bl>10],0.97)
v=np.clip((r-0.55)/(0.92-0.55),0,1)
img=(v*255).astype(np.uint8)
lines=[('T1',590,0),('T2',825,0)]+[(f'L{k+1:02d}',1100+130*k, 0.0 if k<14 else 0.045) for k in range(21)]
for name,c,s in lines:
    # shear-correct: sample rows along slope
    x0,x1=240,1960
    H=200
    strip=np.zeros((H,x1-x0),np.uint8)
    for x in range(x0,x1):
        yc=int(round(c+s*(x-300)))
        strip[:,x-x0]=img[yc-110:yc+90,x]
    im=Image.fromarray(strip)
    # add x ruler every 100 px
    im=im.convert('RGB'); d=ImageDraw.Draw(im)
    for xx in range(0,x1-x0,100):
        d.line([(xx,0),(xx,8)],fill=(255,0,0))
        d.text((xx+2,0),str((xx+x0)//100),fill=(255,0,0))
    im.save(f'{OUT}/C_{name}.png')
