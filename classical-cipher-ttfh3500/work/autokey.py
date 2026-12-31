import sys,numpy as np
sys.path.insert(0,'.')
from qg import score,A
s=open('ct.txt').read().strip()
res=[]
for qmode in ['drop']:
  t=np.array([A.index(c) for c in s if c!='?']); n=len(t)
  for L in range(1,25):
    # ciphertext autokey: P = C - C[i-L] (vig), C[i-L]-C (beau), C + C[i-L] (varbeau)
    for name,f in [('ct-vig',lambda a,b:(a-b)%26),('ct-beau',lambda a,b:(b-a)%26),('ct-var',lambda a,b:(a+b)%26)]:
        p=f(t[L:],t[:-L]); sc=score(p)/(len(p)-3)
        res.append((sc,name,L,''.join(A[x] for x in p[:80])))
    # plaintext autokey vig: P[i]=C[i]-P[i-L]; with primer k: classes alternate sign
    for name in ['pt-vig','pt-beau','pt-var']:
        X=np.zeros(n,int); sign=np.zeros(n,int)
        for i in range(n):
            prev = X[i-L] if i>=L else 0
            psign = sign[i-L] if i>=L else None
            if name=='pt-vig':   # C=P+P' -> P=C-P'
                X[i]=(t[i]-prev)%26; sign[i]= 1 if i<L else -psign  # P = X + sign*k? initial: P=C-k -> X=C, sign=-1
            elif name=='pt-beau': # C=P'-P -> P=P'-C
                X[i]=(prev-t[i])%26; sign[i]= 1 if i<L else psign
            else: # C=P-P' -> P=C+P'
                X[i]=(t[i]+prev)%26; sign[i]= 1 if i<L else psign
        if name=='pt-vig':
            sign=np.array([(-1 if (i//L)%2==0 else 1) for i in range(n)])
        # hill climb k
        cls=np.arange(n)%L
        best=None
        rng=np.random.default_rng(L)
        for r in range(3):
            k=rng.integers(0,26,L)
            dec=lambda k:(X+sign*k[cls])%26
            cur=score(dec(k)); imp=True
            while imp:
                imp=False
                for i in range(L):
                    for v in range(26):
                        o=k[i]; k[i]=v; sc=score(dec(k))
                        if sc>cur: cur=sc; imp=True
                        else: k[i]=o
            if best is None or cur>best[0]: best=(cur,k.copy())
        p=dec(best[1])
        res.append((best[0]/(n-3),name,L,''.join(A[x] for x in p[:80])))
for r in sorted(res,reverse=True)[:12]: print(f'{r[0]:.3f}',r[1:])
