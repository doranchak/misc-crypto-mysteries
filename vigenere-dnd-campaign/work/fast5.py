import sys; sys.path.insert(0,'.')
from common import *
SH=np.arange(26)
def climb5(seg, m, rng, restarts=8):
    W=len(seg); col=np.arange(W)%m
    best=(-1,None)
    for r in range(restarts):
        key=rng.integers(0,26,m); cur=-1
        for it in range(10):
            changed=False
            for j in rng.permutation(m):
                Kmat=np.tile(key[col],(26,1)); Kmat[:,col==j]=SH[:,None]
                P=(seg[None,:]-Kmat)%26
                k=(((P[:,:-4]*26+P[:,1:-3])*26+P[:,2:-2])*26+P[:,3:-1])*26+P[:,4:]
                sc=F5[k].mean(1); v=int(np.argmax(sc))
                if sc[v]>cur+1e-6:
                    cur=float(sc[v])
                    if v!=key[j]: key[j]=v; changed=True
            if not changed: break
        if cur>best[0]: best=(cur,key.copy())
    return best
