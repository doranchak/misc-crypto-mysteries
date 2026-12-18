import sys,random; sys.path.insert(0,'.')
import numpy as np
from score import CT, sc
Q=np.load('quadgrams_en.npy')
B=np.logaddexp.reduce(np.logaddexp.reduce(Q,axis=3),axis=2); B=B-np.logaddexp.reduce(B.ravel())
n=len(CT)
def best_order(chunks):
    k=len(chunks); L=len(chunks[0])
    A=np.array([[np.frombuffer(c.upper().encode(),dtype=np.uint8)-65 for c in chunks]])[0]
    M=np.zeros((k,k))
    for i in range(k):
        for j in range(k):
            M[i,j]=-1e9 if i==j else B[A[i],A[j]].sum()
    # beam search for Hamiltonian path
    beams=[((0.0,(s,))) for s in range(k)]
    for step in range(k-1):
        nb=[]
        for v,path in beams:
            last=path[-1]
            for j in range(k):
                if j in path: continue
                nb.append((v+M[last,j],path+(j,)))
        nb.sort(key=lambda x:-x[0]); beams=nb[:3000]
    out=[]
    for v,path in beams[:200]:
        s=''.join(chunks[p][r] for r in range(L) for p in path)
        out.append((sc(s),path,s))
    out.sort(key=lambda x:-x[0])
    return out[0]
tests={}
rows=[CT[i:i+26] for i in range(0,n,26)]
tests['disp rows (11x26 row perm, read down)']=rows
tests['disp cols (26 col perm, read across)']=[''.join(r[c] for r in rows) for c in range(26)]
for L in (2,11,13,22,26,143):
    tests[f'consecutive chunks L={L}']=[CT[i:i+L] for i in range(0,n,L)]
for W in (2,11,13,22,26,143):
    tests[f'strided cols W={W}']=[CT[c::W] for c in range(W)]
for name,ch in tests.items():
    if len(ch)<2: continue
    b=best_order(ch)
    print(round(b[0],3),name,b[2][:90],flush=True)
