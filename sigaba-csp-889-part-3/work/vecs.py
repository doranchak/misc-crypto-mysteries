import itertools, math, numpy as np
sizes=[0,1,1,2,3,3,4,5,6,1]
OUT=[1,5,5,4,4,3,3,2,2,1]
vecs={}
for perm in itertools.permutations(range(10)):
    n=[0]*5
    for i in range(10): n[OUT[perm[i]]-1]+=sizes[i]
    t=tuple(n); vecs[t]=vecs.get(t,0)+1
print('distinct ordered class-size vectors:',len(vecs))
uns={}
for v,c in vecs.items():
    k=tuple(sorted(v)); uns[k]=uns.get(k,0)+c
print('distinct unordered:',len(uns))
for k,c in sorted(uns.items(), key=lambda x:-x[1])[:10]: print(k,c)
# D for a size vector via inclusion-exclusion over hit sets
from math import comb
def D(n):
    d=np.zeros(32)
    for S in range(1,32):
        # number of 4-subsets whose classes hit exactly S: inclusion-exclusion over subsets of S
        tot=0
        sub=S
        while True:
            # subsets T of S: (-1)^{|S|-|T|} C(sum_{r in T} n_r, 4)
            T=sub
            s=sum(n[r] for r in range(5) if T>>r&1)
            tot+=(-1)**(bin(S).count('1')-bin(T).count('1'))*comb(s,4)
            if sub==0: break
            sub=(sub-1)&S
        d[S]=tot/comb(26,4)
    return d
V=list(vecs.keys()); W=np.array([vecs[v] for v in V],float); W/=W.sum()
Ds=np.array([D(v) for v in V])
assert abs(Ds.sum(1)-1).max()<1e-9
np.save('Ds.npy',Ds); np.save('W.npy',W); np.save('V.npy',np.array(V))
pats=[p for p in range(1,31)]
L=np.log(np.maximum(Ds[:,pats],1e-12))
KL=(Ds[:,pats]*(L-np.log(1/30))).sum(1)
print('KL weighted mean %.3f'%(W@KL))
