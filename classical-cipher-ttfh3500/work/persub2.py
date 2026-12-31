import sys,numpy as np,math,random
sys.path.insert(0,'.')
from qg import Q,A
s=open('ct.txt').read().strip()
t=np.array([A.index(c) for c in s if c!='?']); n=len(t)
p=int(sys.argv[1]); seed=int(sys.argv[2])
rng=random.Random(seed)
cls=np.arange(n)%p
def sc(keys):
    pt=keys[cls,t]
    idx=((pt[:-3]*26+pt[1:-2])*26+pt[2:-1])*26+pt[3:]
    return Q[idx].sum()
best=(-1e9,None)
for restart in range(int(sys.argv[3])):
    keys=np.array([rng.sample(range(26),26) for _ in range(p)])
    cur=sc(keys); T=10.0
    for it in range(200000):
        T=10.0*(0.02/10.0)**(it/200000)
        c=rng.randrange(p); a=rng.randrange(26); b=rng.randrange(26)
        keys[c,a],keys[c,b]=keys[c,b],keys[c,a]
        ns=sc(keys)
        if ns>=cur or rng.random()<math.exp((ns-cur)/T): cur=ns
        else: keys[c,a],keys[c,b]=keys[c,b],keys[c,a]
    if cur>best[0]: best=(cur,keys.copy())
    print(restart,round(cur/(n-3),3),''.join(A[x] for x in keys[cls,t])[:100],flush=True)
