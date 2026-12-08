import numpy as np, sys
from PIL import Image
for p in range(1,15):
    im=np.array(Image.open(f'source/P{p:02d}.jpg').convert('L'))
    b=im<128
    H,W=b.shape
    # ignore footer
    body=b[:int(H*0.955)]
    colsum=body.sum(0)
    ink=colsum>0
    # find runs of ink columns
    runs=[];s=None
    for x in range(W):
        if ink[x] and s is None: s=x
        if not ink[x] and s is not None:
            runs.append((s,x));s=None
    if s is not None: runs.append((s,W))
    # merge runs separated by small gaps (<25px)
    m=[]
    for r in runs:
        if m and r[0]-m[-1][1]<25: m[-1]=(m[-1][0],r[1])
        else: m.append(r)
    print(p, H,W, [(a,b_,b_-a) for a,b_ in m if b_-a>5])
