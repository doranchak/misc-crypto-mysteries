import sys; sys.path.insert(0,'.')
from common import *
SH=np.arange(26)
def anchored(i,nz,nq,L,a=30,b=30,rng=None,restarts=10,lam=0.5):
    s=max(0,i-a); e=min(448,i+nz+nq+b)
    seg=A[s:e]; W=len(seg); pos=np.arange(s,e); col=pos%L
    fixed={}
    for x in range(i,i+nz):
        v=(A[x]+1)%26
        if x%L in fixed and fixed[x%L]!=v: return None
        fixed[x%L]=v
    for x in range(i+nz,i+nz+nq):
        v=(A[x]+10)%26
        if x%L in fixed and fixed[x%L]!=v: return None
        fixed[x%L]=v
    free=[j for j in range(L) if j not in fixed]
    if not free: return None
    best=(-1,None)
    for r in range(restarts):
        key=rng.integers(0,26,L)
        for j,v in fixed.items(): key[j]=v
        cur=-1
        for it in range(12):
            ch=False
            for j in rng.permutation(free):
                Km=np.tile(key,(26,1)); Km[:,j]=SH
                P=(seg[None,:]-Km[:,col])%26
                k=(((P[:,:-4]*26+P[:,1:-3])*26+P[:,2:-2])*26+P[:,3:-1])*26+P[:,4:]
                sc=F5[k].mean(1)
                # key score (cyclic, starting at index 0)
                KK=np.concatenate([Km,Km[:,:4]],axis=1)
                kk=(((KK[:,:-4]*26+KK[:,1:-3])*26+KK[:,2:-2])*26+KK[:,3:-1])*26+KK[:,4:]
                ks=F5[kk].mean(1)
                tot=sc+lam*ks
                v=int(np.argmax(tot))
                if tot[v]>cur+1e-6:
                    cur=float(tot[v])
                    if v!=key[j]: key[j]=v; ch=True
            if not ch: break
        if cur>best[0]: best=(cur,key.copy())
    return best,s,e
if __name__=='__main__':
    rng=np.random.default_rng(5)
    i,nz,nq=map(int,sys.argv[1:4])
    res=[]
    for L in range(5,25):
        r=anchored(i,nz,nq,L,rng=rng)
        if r is None: continue
        (sc,key),s,e=r
        res.append((sc,L,''.join(chr(k+65) for k in key),s,e))
    res.sort(reverse=True)
    for sc,L,k,s,e in res[:6]:
        # rotate key so that printed starting at index of position s
        print(round(sc,1),L,k)
