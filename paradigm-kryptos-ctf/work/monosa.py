import sys;sys.path.insert(0,'.')
from common import *
import numpy as np, random, math
def mono_solve(x, iters=20000, restarts=8, seed=0, m=26):
    """x: int array of symbols 0..m-1. returns best key (symbol->letter idx) and score"""
    rnd=random.Random(seed); x=np.asarray(x)
    def sc(key):
        p=key[x]; k=((p[:-3]*26+p[1:-2])*26+p[2:-1])*26+p[3:]
        return float(Q[k].sum())
    best=(-1e9,None)
    for r in range(restarts):
        key=np.array(rnd.sample(range(26),m)) if m<=26 else None
        cur=sc(key); T0=len(x)*0.02
        for it in range(iters):
            T=T0*(1-it/iters)+0.01
            a=rnd.randrange(m); b=rnd.randrange(26)
            k2=key.copy()
            if b in k2:
                j=int(np.where(k2==b)[0][0]); k2[a],k2[j]=k2[j],k2[a]
            else: k2[a]=b
            s=sc(k2)
            if s>cur or rnd.random()<math.exp((s-cur)/T):
                key=k2;cur=s
        if cur>best[0]: best=(cur,key.copy())
    return best
