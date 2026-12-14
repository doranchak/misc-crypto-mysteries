# Segment lines into glyph boxes via column ink projection (low threshold keeps faint stems).
import json
from PIL import Image, ImageDraw
import numpy as np
base='/Users/doranchak/projects/github/misc-crypto-mysteries/friend-journal-ligature-script/'
L={'8attcdwd157i1':[(11,41),(71,95),(120,150),(179,205),(229,259),(284,313),(338,368),(392,422),(447,476),(506,531),(556,586)],
   'kvc6qjwd157i1':[(10,45),(81,109),(139,174),(203,238),(267,303),(332,367),(401,445),(450,496),(525,560)]}
TH=int(__import__('sys').argv[1]) if len(__import__('sys').argv)>1 else 200
out={}
for n,ls in L.items():
    A=np.array(Image.open(base+'results/'+n+'_strip.png').convert('L')).astype(float)
    vis=Image.open(base+'results/'+n+'_strip.png').convert('RGB')
    dr=ImageDraw.Draw(vis)
    out[n]=[]
    for li,(y0,y1) in enumerate(ls):
        y0=max(0,y0-3); y1=min(A.shape[0],y1+3)
        sub=A[y0:y1]
        bw=sub<TH
        col=bw.sum(0)
        runs=[];s=None
        for x,v in enumerate(col):
            if v>0 and s is None: s=x
            if v==0 and s is not None: runs.append([s,x]); s=None
        if s is not None: runs.append([s,len(col)])
        boxes=[]
        for a,b in runs:
            ys=np.where(bw[:,a:b].any(1))[0]
            boxes.append([a,b,int(ys.min()),int(ys.max())+1])
        out[n].append({'y0':y0,'y1':y1,'boxes':boxes})
        for i,m in enumerate(boxes):
            dr.rectangle((m[0],y0+m[2],m[1]-1,y0+m[3]-1),outline=(255,0,0) if i%2==0 else (0,0,255))
    vis=vis.resize((vis.size[0]*2,vis.size[1]*2),Image.NEAREST)
    vis.save(base+'results/seg2_'+n[:4]+'.png')
json.dump(out,open(base+'results/seg2.json','w'))
for n in out:
    print(n,[len(l['boxes']) for l in out[n]])
