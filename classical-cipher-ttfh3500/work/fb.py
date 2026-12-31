import numpy as np, itertools, sys
sys.path.insert(0,'.')
from qg import Q
s=open('ct.txt').read().strip()
A='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
t=np.array([A.index(c) for c in s if c!='?']); n=len(t)
E=np.log(np.array([8.167,1.492,2.782,4.253,12.702,2.228,2.015,6.094,6.966,0.153,0.772,4.025,2.406,6.749,7.507,1.929,0.095,5.987,6.327,9.056,2.758,0.978,2.360,0.150,1.974,0.074])/100)
# vectorize over all keys K (26^3) and init x (26): shape (26^4,)
K=np.array(list(itertools.product(range(26),repeat=3)))  # 17576x3
res=[]
for lag in [1,2,3,4,5,6]:
  for sP in [1,-1]:        # C = P + sK*K + sP*P[i-lag]  (decrypt P = C - sK*K - sP*Pprev)
    for sK in [1,-1]:
      for sC in [1,-1]:    # also allow C sign (beaufort-ish): P = sC*C - ...
        best=None
        # enumerate keys; prev init: for lag>1 need lag initial values -> use them as part of key? restrict to init = 0 (absorbed approx)
        P=np.zeros((len(K),n),dtype=np.int64)
        for i in range(n):
            prev = P[:,i-lag] if i>=lag else 0
            P[:,i]=(sC*t[i]-sK*K[:,i%3]-sP*prev)%26
        sc=E[P].sum(axis=1)
        j=int(np.argmax(sc))
        res.append((sc[j]/n,lag,sP,sK,sC,''.join(A[x] for x in K[j]),''.join(A[x] for x in P[j][:70])))
for r in sorted(res,reverse=True)[:10]: print(round(r[0],3),r[1:])
