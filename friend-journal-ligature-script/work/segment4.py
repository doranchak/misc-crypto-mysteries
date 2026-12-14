# Segment: columns with ink above the underscore band = glyphs; columns with ink only in the band = underscore.
import json, sys
from PIL import Image
import numpy as np
base='/Users/doranchak/projects/github/misc-crypto-mysteries/friend-journal-ligature-script/'
L={'8attcdwd157i1':[(11,41),(71,95),(120,150),(179,205),(229,259),(284,313),(338,368),(392,422),(447,476),(506,531),(556,586)],
   'kvc6qjwd157i1':[(10,45),(81,109),(139,174),(203,238),(267,303),(332,367),(401,445),(450,496),(525,560)]}
TH=int(sys.argv[1]) if len(sys.argv)>1 else 190
out={}
for n,ls in L.items():
    A=np.array(Image.open(base+'results/'+n+'_strip.png').convert('L')).astype(float)
    out[n]=[]
    for li,(y0,y1) in enumerate(ls):
        y0=max(0,y0-4); y1=min(A.shape[0],y1+4)
        sub=A[y0:y1]
        bw=sub<TH
        # underscore band: rows where many long dark runs exist -> use strong threshold
        strong=sub<110
        rowscore=strong.sum(1)
        # baseline band = last rows with high count
        H=len(rowscore)
        cand=[r for r in range(H//2,H) if rowscore[r]>0.5*rowscore[H//2:].max()]
        b0=min(cand); b1=max(cand)+1
        upper=bw[:max(1,b0-1)]
        col=upper.sum(0)
        lowc=bw[b0-1:b1+2].sum(0)
        runs=[];s=None
        for x,v in enumerate(col):
            if v>0 and s is None: s=x
            if v==0 and s is not None: runs.append([s,x]); s=None
        if s is not None: runs.append([s,len(col)])
        runs=[r for r in runs if (bw[:,r[0]:r[1]].sum()>=8)]
        boxes=[]
        for a,b in runs:
            ys=np.where(bw[:,a:b].any(1))[0]
            boxes.append([int(a),int(b),int(ys.min()),int(ys.max())+1,'g'])
        # underscores: gaps between runs where low band has ink over >=8 columns
        edges=[0]+[x for r in runs for x in r]+[A.shape[1]]
        gaps=[(runs[i][1],runs[i+1][0]) for i in range(len(runs)-1)]
        for a,b in gaps:
            seg=lowc[a:b]>0
            if seg.sum()>=7:
                boxes.append([int(a),int(b),b0,b1,'_'])
        boxes.sort(key=lambda t:t[0])
        out[n].append({'y0':int(y0),'y1':int(y1),'band':[int(b0),int(b1)],'boxes':boxes})
json.dump(out,open(base+'results/seg4.json','w'))
for n in out: print(n,[ (sum(1 for b in l['boxes'] if b[4]=='g'), sum(1 for b in l['boxes'] if b[4]=='_')) for l in out[n]])
