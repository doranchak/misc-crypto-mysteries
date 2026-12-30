# bandview.py tools transcription fulldir page out.jpg  -> renders every band of the page with numbered glyph groups
import sys, re, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
sys.path.insert(0, sys.argv[1])
from parse_tr import parse
P=parse(sys.argv[2]); fulldir=sys.argv[3]; pg=sys.argv[4]; out=sys.argv[5]
p=[x for x in P if x['page']==pg][0]
im=Image.open(f"{fulldir}/{p['scan']}.jpg").convert('RGB')
a=np.asarray(im).astype(int); hsv=np.asarray(im.convert('HSV')).astype(int)
m=(a.max(2)<150)|((hsv[...,1]>70)&(a.max(2)<210))
lab,n=ndimage.label(m,structure=np.ones((3,3)))
comps=[]
for i,sl in enumerate(ndimage.find_objects(lab)):
    area=int((lab[sl]==i+1).sum())
    if area<25: continue
    comps.append(dict(y0=sl[0].start,y1=sl[0].stop,x0=sl[1].start,x1=sl[1].stop,area=area))
rows=np.zeros(m.shape[0])
for c in comps:
    if c['area']>150: rows[c['y0']:c['y1']]+=1
bands=[];y=0
while y<len(rows):
    if rows[y]>0:
        s=y
        while y<len(rows) and rows[y]>0: y+=1
        bands.append([s,y])
    else: y+=1
d=ImageDraw.Draw(im); f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',13)
for bi,(y0,y1) in enumerate(bands):
    cs=sorted([c for c in comps if y0<=(c['y0']+c['y1'])/2<y1],key=lambda c:c['x0'])
    groups=[]
    for c in cs:
        if groups and c['x0']<=groups[-1]['x1']+1:
            g=groups[-1]; g['x1']=max(g['x1'],c['x1']); g['y0']=min(g['y0'],c['y0']); g['y1']=max(g['y1'],c['y1'])
        else: groups.append(dict(c))
    d.text((5,y0),f"B{bi}",fill=(0,128,0),font=f)
    for gi,g in enumerate(groups):
        d.rectangle((g['x0'],g['y0'],g['x1'],g['y1']),outline=(0,160,0))
        d.text((g['x0'],g['y1']+1),str(gi),fill=(200,0,0),font=f)
        print(f"B{bi} g{gi} {g['x0']} {g['y0']} {g['x1']} {g['y1']}")
im.save(out,quality=85)
