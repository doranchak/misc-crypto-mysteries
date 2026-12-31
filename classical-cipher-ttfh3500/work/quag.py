import sys,numpy as np
sys.path.insert(0,'.')
from qg import score,A
s=open('ct.txt').read().strip()
def keyed(w):
    out=''
    for c in w+A:
        if c not in out: out+=c
    return out
res=[]
for kw in ['KRYPTOS','KRYPTOSABCDEFGHIJLMNQUVWXZ'[:7]]:
  AL=keyed(kw)
  for qmode in ['drop','keep']:
    src=[c for c in s if c!='?'] if qmode=='drop' else list(s.replace('?','A'))
    t=np.array([AL.index(c) for c in src]); n=len(t)
    for mode in ['vig','beau']:
      for p in range(1,26):
        dec=lambda k:(t-np.resize(k,n))%26 if mode=='vig' else (np.resize(k,n)-t)%26
        best=None
        for r in range(3):
            k=np.random.default_rng(r*7+p).integers(0,26,p)
            def sc(k): return score(np.array([A.index(AL[x]) for x in dec(k)]))
            cur=sc(k); imp=True
            while imp:
                imp=False
                for i in range(p):
                    for v in range(26):
                        o=k[i]; k[i]=v; x=sc(k)
                        if x>cur: cur=x; imp=True
                        else: k[i]=o
            if best is None or cur>best[0]: best=(cur,k.copy())
        res.append((best[0]/(n-3),kw,qmode,mode,p,''.join(AL[x] for x in best[1]),''.join(AL[x] for x in dec(best[1]))[:80]))
  break
for r in sorted(res,reverse=True)[:10]: print(f'{r[0]:.3f}',r[1:])
