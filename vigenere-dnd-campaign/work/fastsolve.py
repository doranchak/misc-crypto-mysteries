import sys; sys.path.insert(0,'.')
from common import *
SH=np.arange(26)
def climb(seg, m, rng, restarts=6, Qt=Q):
    W=len(seg); col=np.arange(W)%m
    best=(-99,None)
    for r in range(restarts):
        key=rng.integers(0,26,m)
        cur=-99
        for it in range(8):
            changed=False
            for j in rng.permutation(m):
                # all 26 values for key[j]
                Kmat=np.tile(key[col],(26,1)); Kmat[:,col==j]=SH[:,None]
                P=(seg[None,:]-Kmat)%26
                k=((P[:,:-3]*26+P[:,1:-2])*26+P[:,2:-1])*26+P[:,3:]
                sc=Qt[k].mean(1)
                v=int(np.argmax(sc))
                if sc[v]>cur+1e-9:
                    cur=float(sc[v]);
                    if v!=key[j]: key[j]=v; changed=True
            if not changed: break
        if cur>best[0]: best=(cur,key.copy())
    return best
