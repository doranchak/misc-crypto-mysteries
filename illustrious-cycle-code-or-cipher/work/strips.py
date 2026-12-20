# Build per-column strip images (original orientation) by tracking each column's ink centroid.
import sys
from PIL import Image, ImageDraw
import numpy as np
n=np.asarray(Image.open('img/original_norm.png')).astype(float)
ink=(n<140).astype(float)
H,W=ink.shape
starts={1:(10,270),2:(40,218),3:(70,171),4:(10,116),5:(10,74),6:(140,40)}
cols={}
for c,(y0,x0) in starts.items():
    xs=[];x=x0
    for y in range(0,H):
        xs.append(x)
    # tracking
    x=x0; centers={}
    for yc in range(y0,H,20):
        a=max(0,yc-30);b=min(H,yc+30)
        lo=int(max(0,x-22));hi=int(min(W,x+22))
        win=ink[a:b,lo:hi]
        s=win.sum()
        if s>40:
            cx=(win.sum(0)*np.arange(lo,hi)).sum()/s
            x=0.7*x+0.3*cx
        centers[yc]=x
    cols[c]=centers
    print(c, [int(centers[k]) for k in sorted(centers)][::5])
np.save('work/col_centers.npy',cols,allow_pickle=True)
