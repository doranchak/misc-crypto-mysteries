import sys;sys.path.insert(0,'.')
from common import *
import numpy as np
def solve(c,p,PA,CA,restarts=30,seed=0,sign=1):
    rng=np.random.default_rng(seed)
    ci=np.array([CA.index(x) for x in c]);n=len(c)
    PAi=np.array([ord(x)-65 for x in PA])
    col=np.arange(n)%p
    best=(-99,None)
    for r in range(restarts):
        sh=rng.integers(0,26,p)
        cur=-99
        for it in range(30):
            changed=False
            for j in rng.permutation(p):
                S=np.tile(sh,(26,1));S[:,j]=np.arange(26)
                P=PAi[(sign*ci[None,:]-S[:,col])%26] if sign==1 else PAi[(S[:,col]-ci[None,:])%26]
                k=((P[:,:-3]*26+P[:,1:-2])*26+P[:,2:-1])*26+P[:,3:]
                sc=Q[k].mean(1);v=int(np.argmax(sc))
                if sc[v]>cur+1e-9:
                    cur=float(sc[v])
                    if v!=sh[j]:sh[j]=v;changed=True
            if not changed:break
        if cur>best[0]:best=(cur,sh.copy())
    sh=best[1]
    d=''.join(PA[(ci[i]-sh[i%p])%26] if sign==1 else PA[(sh[i%p]-ci[i])%26] for i in range(n))
    return best[0],''.join(CA[x] for x in sh),d
if __name__=='__main__':
    i=int(sys.argv[1]);c=ct(i)
    ps=[int(x) for x in sys.argv[2].split(',')]
    for p in ps:
        res=[]
        for PA,CA,nm in [(A,A,'A/A'),(KA,KA,'KA/KA'),(A,KA,'A/KA'),(KA,A,'KA/A')]:
            for sign in (1,-1):
                s,k,d=solve(c,p,PA,CA,restarts=10,sign=sign)
                res.append((s,nm,'vig' if sign==1 else 'beau',k,d))
        res.sort(key=lambda r:-r[0])
        for r in res[:2]: print(p,round(r[0],3),r[1],r[2],r[3],r[4][:70],flush=True)
