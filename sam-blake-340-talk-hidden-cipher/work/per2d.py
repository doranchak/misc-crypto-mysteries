import sys; sys.path.insert(0,'.')
import numpy as np
from score import CT
Q=np.load('quadgrams_en.npy')
B=np.logaddexp.reduce(np.logaddexp.reduce(Q,axis=3),axis=2); B=B-np.logaddexp.reduce(B.ravel())
a=np.frombuffer(CT.upper().encode(),dtype=np.uint8)-65
n=len(a)
rng=np.random.default_rng(0)
nullv=[B[a,rng.permutation(a)].mean() for _ in range(500)]
mu,sd=np.mean(nullv),np.std(nullv)
res=[]
for H,W in [(11,26),(26,11),(13,22),(22,13),(2,143),(143,2)]:
    g=a.reshape(H,W)
    for dr in range(H):
        for dc in range(W):
            if dr==0 and dc==0: continue
            g2=np.roll(np.roll(g,-dr,axis=0),-dc,axis=1)
            v=B[g,g2].mean()
            res.append(((v-mu)/sd,H,W,dr,dc))
# sections: rows 0-8 of 11x26
g=a.reshape(11,26)[:9]
for dr in range(9):
    for dc in range(26):
        if dr==0 and dc==0: continue
        g2=np.roll(np.roll(g,-dr,axis=0),-dc,axis=1)
        sub=a.reshape(11,26)[:9].ravel()
        nl=[B[sub,rng.permutation(sub)].mean() for _ in range(50)]
        res.append(((B[g,g2].mean()-np.mean(nl))/np.std(nl),'sec9',26,dr,dc))
res.sort(key=lambda x:-x[0])
for r in res[:20]: print(r)
