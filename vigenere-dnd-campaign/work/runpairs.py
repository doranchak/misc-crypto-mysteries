import sys; sys.path.insert(0,'.')
from common import *
n=len(A)
# candidate filler runs: Z^nz Q^nq starting at i ; derived key letter at x = A[x]+1 (Z) or A[x]+10 (Q)
runs=[]
for i in range(n):
    for nz in range(1,6):
        for nq in range(0,5):
            if nz+nq<4 or i+nz+nq>n: continue
            ks={}
            for x in range(i,i+nz): ks[x]=(A[x]+1)%26
            for x in range(i+nz,i+nz+nq): ks[x]=(A[x]+10)%26
            runs.append((i,nz,nq,ks))
print('runs',len(runs))
hits=[]
byStart={}
for r in runs: byStart.setdefault(r[0],[]).append(r)
for r1 in runs:
    e1=r1[0]+r1[1]+r1[2]
    for j in range(e1, min(n, e1+45)):
        for r2 in byStart.get(j,[]):
            for m in range(3,16):
                agree=0; bad=False
                for x,kx in r1[3].items():
                    for y,ky in r2[3].items():
                        if (y-x)%m==0:
                            if kx==ky: agree+=1
                            else: bad=True; break
                    if bad: break
                if not bad and agree>=4:
                    hits.append((agree,m,r1[0],r1[1],r1[2],r2[0],r2[1],r2[2]))
hits.sort(reverse=True)
import pickle; pickle.dump(hits,open('runpairs.pkl','wb'))
for h in hits[:40]: print(h)
print(len(hits))
