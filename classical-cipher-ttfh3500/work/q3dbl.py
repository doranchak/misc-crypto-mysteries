import sys,numpy as np,math,random
sys.path.insert(0,'.')
from qg import Q,A
fn=sys.argv[1]; pa=int(sys.argv[2]); pb=int(sys.argv[3]); seed=int(sys.argv[4]); iters=int(sys.argv[5]); mode=sys.argv[6] if len(sys.argv)>6 else 'vig'
s=open(fn).read().strip()
c=[];ti=[];si=[];j=0
for k,ch in enumerate(s):
    if ch=='?': continue
    c.append(A.index(ch)); ti.append(j); si.append(k); j+=1
c=np.array(c); ti=np.array(ti)%pa; si=np.array(si)%pb; n=len(c)
rng=random.Random(seed)
def score(pt):
    idx=((pt[:-3]*26+pt[1:-2])*26+pt[2:-1])*26+pt[3:]
    return Q[idx].sum()
def dec(perm,ka,kb):
    inv=np.empty(26,int); inv[perm]=np.arange(26)   # inv[letter]=index in AL
    k=ka[ti]+kb[si]
    ci=inv[c]
    x=(ci-k)%26 if mode=='vig' else (k-ci)%26
    return perm[x]
best=(-1e9,)
for rs in range(3):
    perm=np.array(rng.sample(range(26),26)); ka=np.array([rng.randrange(26) for _ in range(pa)]); kb=np.array([rng.randrange(26) for _ in range(pb)])
    cur=score(dec(perm,ka,kb))
    T0,T1=8.0,0.05
    for it in range(iters):
        T=T0*(T1/T0)**(it/iters)
        r=rng.random()
        if r<0.6:
            a,b=rng.randrange(26),rng.randrange(26); perm[a],perm[b]=perm[b],perm[a]
            ns=score(dec(perm,ka,kb))
            if ns>=cur or rng.random()<math.exp((ns-cur)/T): cur=ns
            else: perm[a],perm[b]=perm[b],perm[a]
        else:
            arr=ka if rng.random()<pa/(pa+pb) else kb
            i=rng.randrange(len(arr)); o=arr[i]; arr[i]=rng.randrange(26)
            ns=score(dec(perm,ka,kb))
            if ns>=cur or rng.random()<math.exp((ns-cur)/T): cur=ns
            else: arr[i]=o
    pt=''.join(A[x] for x in dec(perm,ka,kb))
    print(rs,round(cur/(n-3),3),''.join(A[x] for x in perm),pt[:100],flush=True)
