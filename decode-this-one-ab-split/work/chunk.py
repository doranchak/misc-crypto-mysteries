import lm, itertools, numpy as np
from ct import A,B
A1=A.replace('\u241f','#')
Y=A1[:42]
rest=A1[42:]+B
Lc=[]; p=0
for h in [7]*7+[6]: Lc.append(rest[p:p+h]); p+=h
L=[''.join(c[r] for c in Lc if r<len(c)) for r in range(7)]
L4=lm.L4; IDX=lm.IDX
def enc(s): return np.array([IDX[c] for c in lm.norm(s)])
res=[]
opts=[(s,h) for s in (0,1,2) for h in (4,5,6,7) if s+h<=7]
for k in (6,7):
    for combo in itertools.product(opts,repeat=k):
        if sum(h for s,h in combo)!=42: continue
        grid=[['']*k for _ in range(7)]
        p=0
        for j,(s,h) in enumerate(combo):
            for r in range(h): grid[s+r][j]=Y[p]; p+=1
        G=[''.join(row) for row in grid]
        for mode in ('GL','LG'):
            if mode=='GL': P=''.join(G[r]+L[r] for r in range(7))
            else: P=''.join(L[r]+G[r] for r in range(7))
            a=enc(P)
            s=L4[a[:-3],a[1:-2],a[2:-1],a[3:]].sum()
            res.append((s,k,mode,combo,P))
res.sort(key=lambda x:-x[0])
for s,k,mode,combo,P in res[:12]: print(round(s,1),k,mode,combo); print('   ',P)
