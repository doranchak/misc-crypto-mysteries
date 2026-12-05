import sys; sys.path.insert(0,'.')
from common import *
rng=np.random.default_rng(1)
def solve(seg, m, restarts=8, iters=6):
    n=len(seg); col=np.arange(n)%m
    best=(-99,None)
    for r in range(restarts):
        key=rng.integers(0,26,m)
        cur=qs((seg-key[col])%26)
        for it in range(iters):
            improved=False
            for j in range(m):
                bs,bv=cur,key[j]
                for v in range(26):
                    key[j]=v; s=qs((seg-key[col])%26)
                    if s>bs: bs,bv=s,v
                key[j]=bv
                if bs>cur+1e-9: cur=bs; improved=True
            if not improved: break
        if cur>best[0]: best=(cur,key.copy())
    return best
if __name__=='__main__':
    s=int(sys.argv[1]); L=int(sys.argv[2])
    seg=A[s:s+L]
    for m in range(1,16):
        sc,key=solve(seg,m)
        kstr=''.join(chr(k+65) for k in key)
        print(m,round(sc,3),kstr,''.join(chr(x+65) for x in (seg-key[np.arange(L)%m])%26))
