# 2-state HMM (Baum-Welch, many restarts) on the glyph lines: which classes behave as vowels vs consonants.
import numpy as np, collections, sys
def lines_tokens(fn):
    L=[]
    for ln in open(fn):
        p=ln.split()
        if len(p)<3: continue
        L.append([q.rsplit('@',1)[0] for q in p[2:] if q.rsplit('@',1)[0] not in ('.','o')])
    return L
def bw(seqs,V,K=2,iters=200,seed=0):
    rng=np.random.default_rng(seed)
    A=rng.dirichlet(np.ones(K),K); B=rng.dirichlet(np.ones(V),K); pi=np.ones(K)/K
    for it in range(iters):
        An=np.zeros((K,K)); Bn=np.zeros((K,V)); pin=np.zeros(K); ll=0
        for o in seqs:
            T=len(o); al=np.zeros((T,K)); be=np.zeros((T,K)); c=np.zeros(T)
            al[0]=pi*B[:,o[0]]; c[0]=al[0].sum(); al[0]/=c[0]
            for t in range(1,T): al[t]=(al[t-1]@A)*B[:,o[t]]; c[t]=al[t].sum(); al[t]/=c[t]
            be[-1]=1
            for t in range(T-2,-1,-1): be[t]=(A@(B[:,o[t+1]]*be[t+1]))/c[t+1]
            g=al*be; g/=g.sum(1,keepdims=True)
            pin+=g[0]
            for t in range(T-1):
                x=al[t][:,None]*A*(B[:,o[t+1]]*be[t+1])[None,:]; An+=x/x.sum()
            for t in range(T): Bn[:,o[t]]+=g[t]
            ll+=np.log(c).sum()
        A=An/An.sum(1,keepdims=True); B=Bn/Bn.sum(1,keepdims=True); pi=pin/pin.sum()
    return ll,A,B
if __name__=='__main__':
    L=lines_tokens(sys.argv[1])
    syms=sorted(set(x for t in L for x in t)); ix={s:i for i,s in enumerate(syms)}
    seqs=[np.array([ix[x] for x in t]) for t in L]
    best=None
    for sd in range(12):
        r=bw(seqs,len(syms),seed=sd,iters=150)
        if best is None or r[0]>best[0]: best=r
    ll,A,B=best
    cnt=collections.Counter(x for t in L for x in t)
    # state emission share per symbol
    post=(B*np.array([[1],[1]]))/B.sum(0,keepdims=True)
    print('loglik %.1f  transitions\n'%ll,np.round(A,3))
    for s in sorted(syms,key=lambda s:-cnt[s]):
        i=ix[s]; print('%-3s %3d  P(state0)=%.2f'%(s,cnt[s],B[0,i]/(B[0,i]+B[1,i])))
