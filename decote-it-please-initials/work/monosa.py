# simulated annealing simple substitution (no word breaks) on a part; prints score + key; text only if asked
import sys,random,math; sys.path.insert(0,'.')
from common import *
import numpy as np
parts=load_parts(); P=[''.join(w[0] for w in p).upper() for p in parts]
pi=int(sys.argv[1]); show=len(sys.argv)>2
ct=toidx(P[pi]); n=len(ct)
def score(key): 
    return qs(key[ct])*(n-3)
best_all=(-1e9,None)
rng=np.random.default_rng(0)
for r in range(40):
    key=rng.permutation(26); s=score(key); T=3.0
    bs,bk=s,key.copy()
    for it in range(30000):
        T=3.0*(1-it/30000)+0.05
        i,j=rng.integers(0,26,2)
        key[i],key[j]=key[j],key[i]
        s2=score(key)
        if s2>s or rng.random()<math.exp((s2-s)/T): s=s2
        else: key[i],key[j]=key[j],key[i]
        if s>bs: bs,bk=s,key.copy()
    if bs>best_all[0]: best_all=(bs,bk.copy())
    print(r,round(bs/(n-3),3),flush=True) if r%10==0 else None
s,k=best_all
print('best',round(s/(n-3),3))
if show: print(''.join(chr(x+65) for x in k[ct]))
