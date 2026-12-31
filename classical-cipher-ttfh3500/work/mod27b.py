import sys,numpy as np
sys.path.insert(0,'.')
from qg import Q
B='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
s=open('ct.txt').read().strip()
res=[]
for pos in range(27):
  AL=B[:pos]+'?'+B[pos:]
  t=np.array([AL.index(c) for c in s]); n=len(t); M=27
  # map plaintext index->letter index (26 for ?)
  tolet=np.array([B.index(c) if c!='?' else 26 for c in AL])
  Qx=Q
  def score(pt):
    L=tolet[pt]
    bad=(L==26); L=np.where(bad,0,L)
    idx=((L[:-3]*26+L[1:-2])*26+L[2:-1])*26+L[3:]
    w=~(bad[:-3]|bad[1:-2]|bad[2:-1]|bad[3:])
    return Q[idx][w].sum() - 9.0*(~w).sum()
  for mode in ['vig','beau']:
    for p in range(1,27):
        dec=lambda k:(t-np.resize(k,n))%M if mode=='vig' else (np.resize(k,n)-t)%M
        best=None
        for r in range(2):
            k=np.random.default_rng(r*100+p).integers(0,M,p)
            cur=score(dec(k)); imp=True
            while imp:
                imp=False
                for i in range(p):
                    for v in range(M):
                        o=k[i]; k[i]=v; sc=score(dec(k))
                        if sc>cur: cur=sc; imp=True
                        else: k[i]=o
            if best is None or cur>best[0]: best=(cur,k.copy())
        res.append((best[0]/(n-3),pos,mode,p,''.join(AL[x] for x in best[1]),''.join(AL[x] for x in dec(best[1]))[:90]))
  print(pos,sorted(res,reverse=True)[0][:4],flush=True)
for r in sorted(res,reverse=True)[:10]: print(f'{r[0]:.3f}',r[1:])
