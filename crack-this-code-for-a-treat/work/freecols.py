import sys,itertools
sys.path.insert(0,'/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/work')
from qg import score
L2="EECDRTEACOTOACSUNNAUTTRLOOSEUSXFCNSYHTEEYTCTAO";L3="TVAOMNUSEHTPEENHEETSSWTRUNGEGHIWEDLETOOISOAOCL"
t=L2+L3;n=len(t)
k=int(sys.argv[1]);slack=int(sys.argv[2])
base=n/k
res=[]
ranges=[range(max(1,round(base*(i+1))-slack),round(base*(i+1))+slack+1) for i in range(k-1)]
for cuts in itertools.product(*ranges):
    cuts=list(cuts)
    if any(cuts[i]>=cuts[i+1] for i in range(len(cuts)-1)): continue
    b=[0]+cuts+[n]
    segs=[t[b[i]:b[i+1]] for i in range(k)]
    for perm in itertools.permutations(range(k)):
        cols=[segs[p] for p in perm]
        m=max(len(c) for c in cols)
        for align in ('top','bot'):
            if align=='top': p=''.join(c[r] for r in range(m) for c in cols if r<len(c))
            else:
                p=''.join(c[r-(m-len(c))] for r in range(m) for c in cols if r-(m-len(c))>=0)
            res.append((score(p)/(n-3),tuple(b),perm,align,p))
res.sort(reverse=True)
with open(f'/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/results/freecols_k{k}.txt','w') as f:
    for r in res[:200]: f.write(f'{r[0]:.3f} {r[1]} {r[2]} {r[3]} {r[4]}\n')
for r in res[:8]: print(f'{r[0]:.3f} {r[1]} {r[2]} {r[3]} {r[4]}')
