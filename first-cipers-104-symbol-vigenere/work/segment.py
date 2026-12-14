#!/opt/homebrew/bin/python3.11
"""Deskew the photo (-2.5 deg), find ink components per text line, merge into glyph boxes, label bars."""
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage
src=sys.argv[1]; out=sys.argv[2]
im=Image.open(src).convert('L').rotate(-2.5,resample=Image.BICUBIC,fillcolor=255)
im.save(out+'/rot.jpg',quality=92)
a=np.asarray(im).astype(float)
bands=[(340,600),(620,880),(920,1170),(1200,1470),(1490,1790),(1840,2090)]
res=[]
for li,(y0,y1) in enumerate(bands):
    sub=a[y0:y1,60:3950]
    ink=sub<100
    lab,nl=ndimage.label(ink,structure=np.ones((3,3)))
    objs=ndimage.find_objects(lab)
    boxes=[]
    for k,sl in enumerate(objs):
        ys,xs=sl; area=(lab[sl]==k+1).sum()
        if area<60: continue
        boxes.append([xs.start+60,ys.start+y0,xs.stop+60,ys.stop+y0,int(area)])
    boxes.sort()
    # merge boxes overlapping horizontally (with small gap)
    merged=[]
    for b in boxes:
        if merged and b[0] <= merged[-1][2]+6 and not (merged[-1][3]-merged[-1][1]>150 and merged[-1][2]-merged[-1][0]<45) and not ((b[3]-b[1])>150 and (b[2]-b[0])<45):
            m=merged[-1]; merged[-1]=[min(m[0],b[0]),min(m[1],b[1]),max(m[2],b[2]),max(m[3],b[3]),m[4]+b[4]]
        else: merged.append(list(b))
    for b in merged:
        w=b[2]-b[0]; h=b[3]-b[1]
        b.append('BAR' if (h>150 and w<45) else 'G')
    res.append(merged)
json.dump(res,open(out+'/boxes.json','w'))
for li,m in enumerate(res):
    print(li+1, len([b for b in m if b[5]=='G']), len([b for b in m if b[5]=='BAR']), ' '.join(('|' if b[5]=='BAR' else 'g') for b in m))
