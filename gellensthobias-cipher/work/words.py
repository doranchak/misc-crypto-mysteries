"""Find word boxes per text line from column ink gaps; crop each word for review."""
import numpy as np, json, os
from PIL import Image
from scipy import ndimage as ndi
SRC='/Users/doranchak/projects/github/misc-crypto-mysteries/gellensthobias-cipher/original.png'
OUT='/private/tmp/claude-501/-Users-doranchak-projects-github-misc-crypto-mysteries/0e9566a0-2b59-42d6-9beb-1d592d621c78/scratchpad/words'
os.makedirs(OUT,exist_ok=True)
rgb=np.array(Image.open(SRC).convert('RGB')).astype(float)
g=rgb.min(axis=2); bl=rgb[...,2]-rgb[...,0]
bg=ndi.uniform_filter(g,81)
ink=(g<bg*0.80)&(bl<14)
ink=ndi.binary_opening(ink,np.ones((3,3)))
# line centers (left-side y) ; slope dy/dx
lines=[('T1',590),('T2',830)]+[(f'L{k+1:02d}',1100+130*k) for k in range(21)]
def slope_for(name,y):
    return 0.0 if y<2300 else 0.05
img=Image.open(SRC)
res={}
for name,c in lines:
    s=slope_for(name,c)
    prof=np.zeros(2000)
    for x in range(260,1990):
        yc=int(c+s*(x-300))
        prof[x]=ink[yc-45:yc+35,x].sum()
    on=prof>1
    # close small gaps
    on=ndi.binary_closing(on,np.ones(28))
    lab,n=ndi.label(on)
    boxes=[]
    for sl in ndi.find_objects(lab):
        x0,x1=sl[0].start,sl[0].stop
        if x1-x0<25: continue
        boxes.append([x0,x1])
    res[name]=dict(c=c,s=s,boxes=boxes)
    for i,(x0,x1) in enumerate(boxes):
        yc=int(c+s*((x0+x1)/2-300))
        crop=img.crop((x0-15,yc-95,x1+15,yc+85))
        crop=crop.resize((int(crop.size[0]*1.6),int(crop.size[1]*1.6)),Image.LANCZOS)
        crop.save(f'{OUT}/{name}_{i:02d}.png')
    print(name,c,[(b[0],b[1]) for b in boxes])
json.dump(res,open('wordboxes.json','w'),indent=1)
