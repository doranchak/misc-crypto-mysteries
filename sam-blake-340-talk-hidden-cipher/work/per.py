import sys; sys.path.insert(0,'.')
import numpy as np
from score import CT
Q=np.load('quadgrams_en.npy')
# bigram log prob from quadgram marginals
B=np.logaddexp.reduce(np.logaddexp.reduce(Q,axis=3),axis=2)
B=B-np.logaddexp.reduce(B.ravel())
a=np.frombuffer(CT.upper().encode(),dtype=np.uint8)-65
n=len(a)
rng=np.random.default_rng(0)
res=[]
for p in range(1,n):
    # cyclic pairs
    v=B[a,np.roll(a,-p)].mean()
    th=sum(1 for i in range(n) if CT[i]=='t' and CT[(i+p)%n]=='h')
    he=sum(1 for i in range(n) if CT[i]=='h' and CT[(i+p)%n]=='e')
    res.append((v,p,th,he))
res.sort(reverse=True)
for r in res[:15]: print(r)
print('null mean', np.mean([B[a,rng.permutation(a)].mean() for _ in range(200)]), np.std([B[a,rng.permutation(a)].mean() for _ in range(200)]))
