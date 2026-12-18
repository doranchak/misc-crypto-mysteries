import sys; sys.path.insert(0,'/private/tmp/claude-501/s/845569979731/scratchpad/work')
import numpy as np
from math import gcd
from multiprocessing import Pool
from score import CT
Q=np.load('/private/tmp/claude-501/s/845569979731/scratchpad/work/quadgrams_en.npy').ravel()
n=286
a=(np.frombuffer(CT.upper().encode(),dtype=np.uint8)-65).astype(np.int64)
def scores(t):
    idx=((t[:,:-3]*26+t[:,1:-2])*26+t[:,2:-1])*26+t[:,3:]
    return Q[idx].mean(axis=1)
P=[];names=[]
H,W=11,26
for dn in range(1,H):
    for dm in range(1,W):
        if gcd(dm,W)!=1: continue
        o=np.array([((dn*i)%H)*W+(dm*i)%W for i in range(n)])
        inv=np.empty(n,int); inv[o]=np.arange(n)
        P+=[o,inv]; names+=[f'r{dn},{dm}',f'w{dn},{dm}']
P=np.array(P); m=len(P)
def job(i):
    t1=a[P[i]]
    best=(-99,None)
    for j in range(m):
        t2=t1[P[j]]
        T=t2[P]
        s=np.maximum(scores(T),scores(T[:,::-1]))
        k=int(np.argmax(s))
        if s[k]>best[0]: best=(float(s[k]),(names[i],names[j],names[k]))
    return best
if __name__=='__main__':
    print('perms',m,flush=True)
    with Pool(14) as p:
        res=p.map(job,range(m))
    res.sort(reverse=True)
    for r in res[:15]: print(round(r[0],3),r[1])
