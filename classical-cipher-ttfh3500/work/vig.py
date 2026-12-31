import sys,numpy as np
sys.path.insert(0,'.')
from qg import score,A
s=open('ct.txt').read().strip()
t=np.array([A.index(c) for c in s if c!='?'])
n=len(t)
res=[]
for mode in ['vig','beau']:
  for p in range(1,41):
    # direct optimisation: each key letter independently by quadgram hill climbing
    best=None
    rng=np.random.default_rng(p)
    for r in range(4):
        key=rng.integers(0,26,p)
        def dec(key):
            k=np.resize(key,n)
            return (t-k)%26 if mode=='vig' else (k-t)%26
        cur=score(dec(key))
        improved=True
        while improved:
            improved=False
            for i in range(p):
                for v in range(26):
                    if v==key[i]: continue
                    old=key[i]; key[i]=v
                    sc=score(dec(key))
                    if sc>cur: cur=sc; improved=True
                    else: key[i]=old
        if best is None or cur>best[0]: best=(cur,key.copy())
    pt=''.join(A[x] for x in ((t-np.resize(best[1],n))%26 if mode=='vig' else (np.resize(best[1],n)-t)%26))
    res.append((best[0]/(n-3),mode,p,''.join(A[x] for x in best[1]),pt[:80]))
for r in sorted(res,reverse=True)[:15]: print(f'{r[0]:.3f}',r[1:])
