import random, sys, itertools
sys.path.insert(0,'.')
from detect import cyc_score
c=[int(x) for x in open('cipher.num').read().split()]
M=57; P=6; N=len(c)
best=[]
for t in range(10):
    random.seed(100+t)
    d=c[:]
    for a in range(P):
        idx=list(range(a,N,P)); vals=[d[i] for i in idx]; random.shuffle(vals)
        for i,v in zip(idx,vals): d[i]=v
    W=46
    feas=[[k for k in range(M) if all((v-k)%M<W for v in d[a::P])] for a in range(P)]
    b=max(cyc_score([(v-ks[i%P])%M for i,v in enumerate(d)],M) for ks in itertools.product(*feas))
    best.append(b)
print('within-column shuffles, best cyc score over all 10800 window-feasible keys:', best)
