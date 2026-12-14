import numpy as np, sys
Ds=np.load('Ds.npy'); W=np.load('W.npy')
pats=list(range(1,31))
X=Ds[:,pats]
def kl(P,Q):
    with np.errstate(divide="ignore",invalid="ignore"):
        t=np.where(P>0,P*(np.log(np.where(P>0,P,1))-np.log(np.where(Q>0,Q,1e-300))),0.0)
    return t.sum(-1)
rng=np.random.default_rng(1)
out={}
for M in [1,4,8,16,32,64,128,256]:
    best=None
    for rep in range(3 if M>1 else 1):
        idx=rng.choice(len(X),M,replace=False,p=W)
        C=X[idx].copy()
        for it in range(60):
            d=np.stack([kl(X,C[j]) for j in range(M)],1)
            a=d.argmin(1)
            newC=np.array([ (W[a==j,None]*X[a==j]).sum(0)/W[a==j].sum() if (a==j).any() else X[rng.choice(len(X),p=W)] for j in range(M)])
            if np.allclose(newC,C): break
            C=newC
        d=np.stack([kl(X,C[j]) for j in range(M)],1)
        loss=(W*d.min(1)).sum()
        if best is None or loss<best[0]: best=(loss,C)
    loss,C=best
    gain=(W*kl(X,np.full(30,1/30))).sum()
    print('M=%d  avg loss %.3f nats/step  (avg KL vs uniform %.3f) -> expected genuine %.1f nats over 99 steps'%(M,loss,gain,99*(gain-loss)))
    full=np.zeros((M,32)); full[:,pats]=C
    np.savetxt('lanes_%d.txt'%M, full, fmt='%.8e')
