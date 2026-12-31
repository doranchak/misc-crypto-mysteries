import sys,numpy as np
sys.path.insert(0,'.')
from qg import score,A
s=open('ct.txt').read().strip()
t=[];pos=[];j=0
for c in s:
    if c=='?': j=0; continue
    t.append(A.index(c)); pos.append(j); j+=1
t=np.array(t); pos=np.array(pos); n=len(t)
res=[]
for mode in ['vig','beau','var']:
  for p in range(1,30):
    cls=pos%p
    def dec(key):
        k=key[cls]
        return (t-k)%26 if mode=='vig' else ((k-t)%26 if mode=='beau' else (t+k)%26)
    best=None
    for r in range(3):
        key=np.random.default_rng(r+p).integers(0,26,p)
        cur=score(dec(key)); imp=True
        while imp:
            imp=False
            for i in range(p):
                for v in range(26):
                    o=key[i]; key[i]=v; sc=score(dec(key))
                    if sc>cur: cur=sc; imp=True
                    else: key[i]=o
        if best is None or cur>best[0]: best=(cur,key.copy())
    res.append((best[0]/(n-3),mode,p,''.join(A[k] for k in best[1]),''.join(A[x] for x in dec(best[1]))[:70]))
for r in sorted(res,reverse=True)[:8]: print(f'{r[0]:.3f}',r[1:])
# also IC per period on restarted positions
from collections import Counter
def ic(x):
    n=len(x); return sum(v*(v-1) for v in Counter(x).values())/(n*(n-1))*26
print([ (p,round(np.mean([ic(list(t[pos%p==i])) for i in range(p)]),2)) for p in range(1,25)])
