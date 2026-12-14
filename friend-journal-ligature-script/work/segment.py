# Segment each text line into glyph boxes using connected components + x-overlap merging.
import json
from PIL import Image, ImageDraw
import numpy as np
from scipy import ndimage
base='/Users/doranchak/projects/github/misc-crypto-mysteries/friend-journal-ligature-script/'
L={'8attcdwd157i1':[(11,41),(71,95),(120,150),(179,205),(229,259),(284,313),(338,368),(392,422),(447,476),(506,531),(556,586)],
   'kvc6qjwd157i1':[(10,45),(81,109),(139,174),(203,238),(267,303),(332,367),(401,445),(450,496),(525,560)]}
out={}
for n,ls in L.items():
    im=Image.open(base+'results/'+n+'_strip.png').convert('L')
    A=np.array(im).astype(float)
    vis=Image.open(base+'results/'+n+'_strip.png').convert('RGB')
    dr=ImageDraw.Draw(vis)
    out[n]=[]
    for li,(y0,y1) in enumerate(ls):
        y0=max(0,y0-4); y1=min(A.shape[0],y1+4)
        sub=A[y0:y1]
        bw=sub<150
        lab,k=ndimage.label(bw,structure=np.ones((3,3)))
        objs=ndimage.find_objects(lab)
        comps=[]
        for i,s in enumerate(objs):
            ys,xs=s
            area=(lab[s]==i+1).sum()
            if area<4: continue
            comps.append([int(xs.start),int(xs.stop),int(ys.start),int(ys.stop),int(area)])
        comps.sort()
        # classify underscores: wide flat comps near bottom
        H=y1-y0
        items=[]
        for c in comps:
            w=c[1]-c[0]; h=c[3]-c[2]
            items.append(c)
        # merge by x overlap
        merged=[]
        for c in items:
            if merged and c[0] < merged[-1][1]-1:
                m=merged[-1]
                m[0]=min(m[0],c[0]); m[1]=max(m[1],c[1]); m[2]=min(m[2],c[2]); m[3]=max(m[3],c[3]); m[4]+=c[4]
            else:
                merged.append(list(c))
        out[n].append({'y0':y0,'y1':y1,'boxes':merged})
        for m in merged:
            dr.rectangle((m[0],y0+m[2],m[1]-1,y0+m[3]-1),outline=(255,0,0))
    vis=vis.resize((vis.size[0]*2,vis.size[1]*2),Image.NEAREST)
    vis.save(base+'results/seg_'+n[:4]+'.png')
json.dump(out,open(base+'results/seg.json','w'))
for n in out:
    print(n,[len(l['boxes']) for l in out[n]])
