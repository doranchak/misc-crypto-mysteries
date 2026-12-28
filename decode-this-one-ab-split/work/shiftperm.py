import lm, itertools, numpy as np
from ct import A,B
A1=A.replace('\u241f','#')
Y=A1[:42]
cols=[Y[i*6:i*6+6] for i in range(7)]
rest=A1[42:]+B
Lc=[]; p=0
for h in [7]*7+[6]: Lc.append(rest[p:p+h]); p+=h
L=[''.join(c[r] for c in Lc if r<len(c)) for r in range(7)]
L4=lm.L4; IDX=lm.IDX
def enc(s): return [IDX[c] for c in lm.norm(s)]
# score each row segment in context: L[r][-3:] + R_r + L[r+1][:3]
best=[]
res=[]
for perm in itertools.permutations(range(5)):
    for shifts in itertools.product(range(6),repeat=5):
        tot=0.0
        rows=[]
        for r in range(6):
            seg=''.join(cols[perm[j]][(r+shifts[j])%6] for j in range(5))+cols[5][r]+cols[6][r]
            rows.append(seg)
        P=''.join(L[r]+(rows[r] if r<6 else '') for r in range(7))
        a=enc(P)
        s=L4[a[:-3],a[1:-2],a[2:-1],a[3:]].sum()
        res.append((s,perm,shifts))
res.sort(reverse=True)
for s,perm,shifts in res[:15]:
    rows=[''.join(cols[perm[j]][(r+shifts[j])%6] for j in range(5))+cols[5][r]+cols[6][r] for r in range(6)]
    print(round(s,1),perm,shifts,'|'.join(rows))
