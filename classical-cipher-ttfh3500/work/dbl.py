import sys,numpy as np
sys.path.insert(0,'.')
from qg import score,A
s=open('ct.txt').read().strip()
pa=int(sys.argv[1]); pb=int(sys.argv[2]); alpha=sys.argv[3] if len(sys.argv)>3 else A
def keyed(w):
    out=''
    for c in w+A:
        if c not in out: out+=c
    return out
AL=keyed(alpha)
t=[];ti=[];si=[];j=0
for k,c in enumerate(s):
    if c=='?': continue
    t.append(AL.index(c)); ti.append(j); si.append(k); j+=1
t=np.array(t); ti=np.array(ti)%pa; si=np.array(si)%pb; n=len(t)
toA=np.array([A.index(c) for c in AL])
best=None
for mode in ['vig','beau','var']:
  for r in range(8):
    rng=np.random.default_rng(r)
    ka=rng.integers(0,26,pa); kb=rng.integers(0,26,pb)
    def dec(ka,kb):
        k=ka[ti]+kb[si]
        x=(t-k)%26 if mode=='vig' else ((k-t)%26 if mode=='beau' else (t+k)%26)
        return toA[x]
    cur=score(dec(ka,kb)); imp=True
    while imp:
        imp=False
        for arr in (ka,kb):
            for i in range(len(arr)):
                for v in range(26):
                    o=arr[i]; arr[i]=v; sc=score(dec(ka,kb))
                    if sc>cur: cur=sc; imp=True
                    else: arr[i]=o
    if best is None or cur>best[0]:
        best=(cur,mode,ka.copy(),kb.copy(),''.join(A[x] for x in dec(ka,kb)))
print(round(best[0]/(n-3),3),best[1],''.join(AL[x] for x in best[2]),''.join(AL[x] for x in best[3]),best[4][:120])
