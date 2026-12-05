import sys; sys.path.insert(0,'.')
from common import *
FZ=np.load('F5zq.npy'); SH=np.arange(26)
def anchored(i,nz,nq,L,s,e,rng,restarts=12,lam=0.0):
    seg=A[s:e]; col=np.arange(s,e)%L
    fixed={}
    for x in range(i,i+nz+nq):
        v=(A[x]+(1 if x<i+nz else 10))%26
        if x%L in fixed and fixed[x%L]!=v: return None
        fixed[x%L]=v
    free=[j for j in range(L) if j not in fixed]
    best=(-1,None)
    for r in range(restarts):
        key=rng.integers(0,26,L)
        for j,v in fixed.items(): key[j]=v
        cur=-1
        if not free:
            P=(seg-key[col])%26; k=(((P[:-4]*26+P[1:-3])*26+P[2:-2])*26+P[3:-1])*26+P[4:]
            return (float(FZ[k].mean()),key)
        for it in range(12):
            ch=False
            for j in rng.permutation(free):
                Km=np.tile(key,(26,1)); Km[:,j]=SH
                P=(seg[None,:]-Km[:,col])%26
                k=(((P[:,:-4]*26+P[:,1:-3])*26+P[:,2:-2])*26+P[:,3:-1])*26+P[:,4:]
                sc=FZ[k].mean(1)
                if lam:
                    KK=np.concatenate([Km,Km[:,:4]],axis=1)
                    kk=(((KK[:,:-4]*26+KK[:,1:-3])*26+KK[:,2:-2])*26+KK[:,3:-1])*26+KK[:,4:]
                    sc=sc+lam*F5[kk].mean(1)
                v=int(np.argmax(sc))
                if sc[v]>cur+1e-6:
                    cur=float(sc[v])
                    if v!=key[j]: key[j]=v; ch=True
            if not ch: break
        if cur>best[0]: best=(cur,key.copy())
    return best
if __name__=='__main__':
    rng=np.random.default_rng(9)
    i,nz,nq,s,e=map(int,sys.argv[1:6])
    res=[]
    for L in range(max(4,nz+nq),21):
        r=anchored(i,nz,nq,L,s,e,rng)
        if r: res.append((r[0],L,''.join(chr(k+65) for k in r[1])))
    res.sort(reverse=True)
    for r in res[:6]: print(round(r[0],1),r[1],r[2])
