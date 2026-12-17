import sys,random,math; sys.path.insert(0,'.')
from common import *
import numpy as np
rng=np.random.default_rng(5)
pt='ITWASTHEBESTOFTIMESITWASTHEWORSTOFTIMESITWASTHEAGEOFWISDOMITWASTHEAGEOF'[:70]
perm=rng.permutation(26); ct=perm[toidx(pt)]
def solve(ct,restarts=20,iters=30000):
    n=len(ct); best=-99
    for r in range(restarts):
        key=rng.permutation(26); s=qs(key[ct])
        for it in range(iters):
            T=0.15*(1-it/iters)+0.003
            i,j=rng.integers(0,26,2); key[i],key[j]=key[j],key[i]
            s2=qs(key[ct])
            if s2>=s or rng.random()<math.exp((s2-s)/T): s=s2
            else: key[i],key[j]=key[j],key[i]
            if s>best: best=s; bk=key.copy()
    return best,bk
print('planted true',round(qs(toidx(pt)),3))
b,k=solve(ct); print('planted solved',round(b,3))
parts=load_parts(); P=[''.join(w[0] for w in p).upper() for p in parts]
b,k=solve(toidx(P[2])); print('part3',round(b,3))
sh=toidx(P[2]).copy(); rng.shuffle(sh); b,k=solve(sh); print('part3 shuffled',round(b,3))
