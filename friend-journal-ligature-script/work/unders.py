# Detect underscore word-dividers: runs of columns with ink only in the baseline band.
import json, numpy as np
from PIL import Image
base='/Users/doranchak/projects/github/misc-crypto-mysteries/friend-journal-ligature-script/'
L={'8attcdwd157i1':[(11,41),(71,95),(120,150),(179,205),(229,259),(284,313),(338,368),(392,422),(447,476),(506,531),(556,581)],
   'kvc6qjwd157i1':[(10,45),(81,109),(139,174),(203,238),(267,303),(332,367),(401,440),(452,496),(525,560)]}
tr={}; cur=None
for l in open(base+'results/transcription.txt'):
    l=l.strip()
    if not l or l.startswith('#'): continue
    if l.startswith('['): cur=l[1:-1]; tr[cur]=[]; continue
    tr[cur].append(l.split())
out={}
for n in L:
    A=np.array(Image.open(base+'results/'+n+'_strip.png').convert('L')).astype(float)
    if n.startswith('kvc6'): A[440:488,119:127]=255
    out[n]=[]
    for li,(y0,y1) in enumerate(L[n]):
        y0=max(0,y0-4); y1=min(A.shape[0]-1,y1+4)
        sub=A[y0:y1]; H=sub.shape[0]
        strong=sub<110; rs=strong.sum(1)
        cand=[r for r in range(H//2,H) if rs[r]>0.5*rs[H//2:].max()]
        b0=min(cand)
        up=(sub[:b0-2]<200).sum(0); band=(sub[b0-2:]<140).sum(0)
        runs=[];s=None
        for x in range(sub.shape[1]):
            v= up[x]==0 and band[x]>0
            if v and s is None: s=x
            if not v and s is not None:
                if x-s>=5: runs.append((s,x))
                s=None
        nu=sum(1 for t in tr[n][li] if t=='_')
        out[n].append({'y0':y0,'y1':y1,'band':int(b0),'unders':runs})
        print(n[:4],li+1,'detected',len(runs),'expected',nu, runs if len(runs)!=nu else '')
json.dump(out,open(base+'results/underscores.json','w'))
