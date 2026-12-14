# Segment lines: remove underscore bars (thick horizontal runs at the baseline), then split by column projection.
import json, sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from scipy import ndimage
base='/Users/doranchak/projects/github/misc-crypto-mysteries/friend-journal-ligature-script/'
L={'8attcdwd157i1':[(11,41),(71,95),(120,150),(179,205),(229,259),(284,313),(338,368),(392,422),(447,476),(506,531),(556,586)],
   'kvc6qjwd157i1':[(10,45),(81,109),(139,174),(203,238),(267,303),(332,367),(401,445),(450,496),(525,560)]}
TH=170
out={}
fnt=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',14)
for n,ls in L.items():
    A=np.array(Image.open(base+'results/'+n+'_strip.png').convert('L')).astype(float)
    out[n]=[]
    for li,(y0,y1) in enumerate(ls):
        y0=max(0,y0-4); y1=min(A.shape[0],y1+4)
        sub=A[y0:y1].copy()
        bw=sub<TH
        # underscore: connected comps that are wide (w>=9), flat (h<=7), in the lower part
        lab,k=ndimage.label(bw,structure=np.ones((3,3)))
        unders=[]
        for i,s in enumerate(ndimage.find_objects(lab)):
            ys,xs=s; h=ys.stop-ys.start; w=xs.stop-xs.start
            m=lab[s]==i+1
            # rows where comp has long horizontal run
            rowsum=m.sum(1)
            longrows=np.where(rowsum>=9)[0]
            if len(longrows)==0: continue
            r0=ys.start+longrows.min(); r1=ys.start+longrows.max()+1
            if r0 > (y1-y0)*0.55 and r1-r0<=7:
                # remove the bar rows only for columns where the bar exists
                bar=np.zeros_like(bw)
                bar[r0-1:r1+1, xs.start:xs.stop]=True
                segs=np.where(bw[r0:r1, xs.start:xs.stop].sum(0)>= (r1-r0)*0.6)[0]
                if len(segs)>=9:
                    # find contiguous run of bar columns
                    xa=xs.start+segs.min(); xb=xs.start+segs.max()+1
                    unders.append([int(xa),int(xb),int(r0),int(r1)])
        bw2=bw.copy()
        for xa,xb,r0,r1 in unders:
            bw2[max(0,r0-1):r1+1, xa:xb]=False
        col=bw2.sum(0)
        runs=[];s=None
        for x,v in enumerate(col):
            if v>0 and s is None: s=x
            if v==0 and s is not None: runs.append([s,x]); s=None
        if s is not None: runs.append([s,len(col)])
        boxes=[]
        for a,b in runs:
            ys=np.where(bw2[:,a:b].any(1))[0]
            if (b-a)*(ys.max()-ys.min()+1)<6: continue
            boxes.append([int(a),int(b),int(ys.min()),int(ys.max())+1,'g'])
        for u in unders: boxes.append([u[0],u[1],u[2],u[3],'_'])
        boxes.sort(key=lambda b:(b[0]+b[1])/2)
        out[n].append({'y0':int(y0),'y1':int(y1),'boxes':boxes})
json.dump(out,open(base+'results/seg3.json','w'))
for n in out: print(n,[len(l['boxes']) for l in out[n]])
