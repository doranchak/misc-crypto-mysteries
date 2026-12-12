import sys;sys.path.insert(0,'.')
from common import *
import numpy as np
def chains(c,L,PA,CA,mode):
    """plaintext-autokey: key letter for pos i = primer[i] (i<L) else plaintext[i-L].
    shift = CA.index(keyletter). vig: p=PA[(ci-sh)], beau: p=PA[(sh-ci)], var: p=PA[ci+sh].
    returns D: array (L,26,n) partial plaintexts per column/primer (-1 elsewhere)"""
    n=len(c);ci=[CA.index(x) for x in c]
    PAi=[ord(x)-65 for x in PA]; CAidx={ch:i for i,ch in enumerate(CA)}
    D=-np.ones((L,26,n),dtype=np.int64)
    for j in range(L):
        for v in range(26):
            k=CA[v]  # primer letter
            for i in range(j,n,L):
                sh=CAidx[k]
                if mode=='vig': x=(ci[i]-sh)%26
                elif mode=='beau': x=(sh-ci[i])%26
                else: x=(ci[i]+sh)%26
                p=PA[x];D[j,v,i]=PAi[x];k=p
    return D
def solve(c,L,PA,CA,mode,restarts=10,seed=0):
    rng=np.random.default_rng(seed);D=chains(c,L,PA,CA,mode);n=len(c)
    best=(-99,None)
    for r in range(restarts):
        pr=rng.integers(0,26,L);cur=-99
        for it in range(20):
            ch=False
            for j in rng.permutation(L):
                base=D[np.arange(L),pr].max(0)  # assemble (each pos belongs to one column)
                P=np.tile(base,(26,1));mask=np.arange(n)%L==j
                P[:,mask]=D[j][:,mask]
                k=((P[:,:-3]*26+P[:,1:-2])*26+P[:,2:-1])*26+P[:,3:]
                sc=Q[k].mean(1);v=int(np.argmax(sc))
                if sc[v]>cur+1e-9:
                    cur=float(sc[v])
                    if v!=pr[j]:pr[j]=v;ch=True
            if not ch:break
        if cur>best[0]:best=(cur,pr.copy())
    pr=best[1];P=D[np.arange(L),pr].max(0)
    return best[0],''.join(CA[x] for x in pr),''.join(A[x] for x in P)
if __name__=='__main__':
    i=int(sys.argv[1]);c=ct(i);res=[]
    for L in range(1,int(sys.argv[2])+1):
        for PA,CA,nm in [(A,A,'A/A'),(KA,KA,'KA/KA'),(A,KA,'A/KA'),(KA,A,'KA/A')]:
            for mode in ('vig','beau','var'):
                s,k,d=solve(c,L,PA,CA,mode,restarts=4)
                res.append((s,L,nm,mode,k,d))
    res.sort(key=lambda r:-r[0])
    for r in res[:4]: print(round(r[0],3),r[1],r[2],r[3],r[4],r[5][:70])
