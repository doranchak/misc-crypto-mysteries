import sys;sys.path.insert(0,'.')
from common import *
import random
def ak_dec(c,primer,PA=A,CA=A,beau=False):
    # plaintext autokey; key letters are plaintext letters (as letters), shift = CA.index(keyletter)
    L=len(primer);out=[]
    for i,ch in enumerate(c):
        k=primer[i] if i<L else out[i-L]
        sh=CA.index(k)
        if not beau: out.append(PA[(CA.index(ch)-sh)%26])
        else: out.append(PA[(sh-CA.index(ch))%26])
    return ''.join(out)
def solve(c,L,PA,CA,beau=False,restarts=6,seed=1):
    rnd=random.Random(seed);best=(-99,None,None)
    for r in range(restarts):
        pr=[rnd.choice(A) for _ in range(L)]
        cur=qs(ak_dec(c,pr,PA,CA,beau));imp=True
        while imp:
            imp=False
            for j in range(L):
                for v in A:
                    if v==pr[j]:continue
                    o=pr[j];pr[j]=v;s=qs(ak_dec(c,pr,PA,CA,beau))
                    if s>cur+1e-9:cur=s;imp=True
                    else: pr[j]=o
        if cur>best[0]:best=(cur,''.join(pr),ak_dec(c,pr,PA,CA,beau))
    return best
if __name__=='__main__':
    i=int(sys.argv[1]);c=ct(i)
    res=[]
    for L in range(1,int(sys.argv[2])+1):
        for PA,CA,n in [(A,A,'A/A'),(KA,KA,'KA/KA'),(A,KA,'A/KA'),(KA,A,'KA/A')]:
            for beau in (False,True):
                s,pr,d=solve(c,L,PA,CA,beau,restarts=3)
                res.append((s,L,n,beau,pr,d))
    res.sort(key=lambda r:-r[0])
    for r in res[:6]: print(round(r[0],3),r[1],r[2],'beau' if r[3] else 'vig',r[4],r[5][:70])
