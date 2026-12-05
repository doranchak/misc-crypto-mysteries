import sys; sys.path.insert(0,'.')
from common import *
FZ=np.load('F5zq.npy')
SH=np.arange(26)
def climb(seg, m, rng, restarts=6, T=FZ):
    W=len(seg); col=np.arange(W)%m
    best=(-1,None)
    for r in range(restarts):
        key=rng.integers(0,26,m); cur=-1
        for it in range(10):
            ch=False
            for j in rng.permutation(m):
                Km=np.tile(key[col],(26,1)); Km[:,col==j]=SH[:,None]
                P=(seg[None,:]-Km)%26
                k=(((P[:,:-4]*26+P[:,1:-3])*26+P[:,2:-2])*26+P[:,3:-1])*26+P[:,4:]
                sc=T[k].mean(1); v=int(np.argmax(sc))
                if sc[v]>cur+1e-6:
                    cur=float(sc[v])
                    if v!=key[j]: key[j]=v; ch=True
            if not ch: break
        if cur>best[0]: best=(cur,key.copy())
    return best
if __name__=='__main__':
    W=int(sys.argv[1]); step=int(sys.argv[2])
    rng=np.random.default_rng(21)
    ms=range(3,17)
    nul={m:[] for m in ms}
    for t in range(10):
        seg=rng.permutation(A)[:W]
        for m in ms: nul[m].append(climb(seg,m,rng,restarts=4)[0])
    print('null max',{m:round(max(v),1) for m,v in nul.items()},flush=True)
    out=[]
    for s in range(0,448-W+1,step):
        for m in ms:
            sc,key=climb(A[s:s+W],m,rng,restarts=4)
            out.append((sc,s,m,''.join(chr(k+65) for k in key)))
    import pickle; pickle.dump((out,nul),open(f'scanzq_{W}.pkl','wb'))
    out.sort(reverse=True)
    for o in out[:40]: print(round(o[0],1),o[1:])
