import sys;sys.path.insert(0,'.')
from common import *
import random
def solve(c,p,PA,CA,restarts=20,seed=1):
    rnd=random.Random(seed)
    ci=[CA.index(ch) for ch in c]
    best=(-99,None)
    for r in range(restarts):
        sh=[rnd.randrange(26) for _ in range(p)]
        def dec(sh): return ''.join(PA[(ci[i]-sh[i%p])%26] for i in range(len(c)))
        cur=qs(dec(sh))
        improved=True
        while improved:
            improved=False
            for j in range(p):
                for v in range(26):
                    if v==sh[j]: continue
                    old=sh[j]; sh[j]=v; s=qs(dec(sh))
                    if s>cur+1e-9: cur=s; improved=True
                    else: sh[j]=old
        if cur>best[0]: best=(cur,sh[:],dec(sh))
    return best
if __name__=='__main__':
    i=int(sys.argv[1]); p=int(sys.argv[2])
    c=ct(i)
    for PA,CA,n in [(A,A,'A/A'),(KA,KA,'KA/KA'),(A,KA,'A/KA'),(KA,A,'KA/A')]:
        s,sh,d=solve(c,p,PA,CA)
        key=''.join(CA[x] for x in sh)
        print(n,round(s,3),key,d[:80])
