import numpy as np, json
from PIL import Image
from scipy import ndimage as ndi
out=[]
gaps_all=[]
for p in range(1,15):
    im=np.array(Image.open(f'source/P{p:02d}.jpg').convert('L'))
    b=im<128
    H,W=b.shape
    body=b[:int(H*0.955)].copy()
    # remove specks
    lab,n=ndi.label(body)
    sizes=ndi.sum(body,lab,range(1,n+1))
    for i,s in enumerate(sizes):
        if s<40: body[lab==i+1]=False
    colsum=body.sum(0); ink=colsum>0
    runs=[];s=None
    for x in range(W):
        if ink[x] and s is None: s=x
        if not ink[x] and s is not None: runs.append([s,x]);s=None
    m=[]
    for r in runs:
        if m and r[0]-m[-1][1]<40: m[-1][1]=r[1]
        else: m.append(r)
    m=[r for r in m if r[1]-r[0]>60]
    for ci,(x0,x1) in enumerate(m):
        sub=body[:,x0:x1]
        rs=sub.sum(1)>0
        # row runs
        rr=[];s=None
        for y in range(len(rs)):
            if rs[y] and s is None: s=y
            if not rs[y] and s is not None: rr.append([s,y]);s=None
        if s is not None: rr.append([s,len(rs)])
        for k in range(1,len(rr)): gaps_all.append(rr[k][0]-rr[k-1][1])
        for (y0,y1) in rr:
            xs=np.where(sub[y0:y1].sum(0)>0)[0]
            out.append(dict(page=p,col=ci+1,y0=y0,y1=y1,x0=int(x0+xs[0]),x1=int(x0+xs[-1]+1)))
print(len(out))
import collections
h=collections.Counter([g//5*5 for g in gaps_all])
print(sorted(h.items()))
json.dump(out,open('work/pieces_rowgap.json','w'))
