import sys,numpy as np
sys.path.insert(0,'.')
from qg import Q,A
s=open('ct.txt').read().strip()
t=np.array([A.index(c) if c!='?' else 0 for c in s]); n=len(t)
bad=np.array([c=='?' for c in s])
w=~(bad[:-3]|bad[1:-2]|bad[2:-1]|bad[3:])
def score(p):
    idx=((p[:-3]*26+p[1:-2])*26+p[2:-1])*26+p[3:]
    return Q[idx][w].sum()
res=[]
for mode in ['vig','beau','var']:
  for p in range(1,41):
    dec=lambda k:(t-np.resize(k,n))%26 if mode=='vig' else ((np.resize(k,n)-t)%26 if mode=='beau' else (t+np.resize(k,n))%26)
    best=None
    for r in range(3):
        k=np.random.default_rng(r*11+p).integers(0,26,p)
        cur=score(dec(k)); imp=True
        while imp:
            imp=False
            for i in range(p):
                for v in range(26):
                    o=k[i]; k[i]=v; x=score(dec(k))
                    if x>cur: cur=x; imp=True
                    else: k[i]=o
        if best is None or cur>best[0]: best=(cur,k.copy())
    pt=''.join('?' if bad[i] else A[x] for i,x in enumerate(dec(best[1])))
    res.append((best[0]/w.sum(),mode,p,''.join(A[x] for x in best[1]),pt[:80]))
for r in sorted(res,reverse=True)[:8]: print(f'{r[0]:.3f}',r[1:])
for r in res:
    if r[2] in (13,26): print(f'{r[0]:.3f}',r[1:])
