import sys; sys.path.insert(0,'.')
from score import sc, CT
from math import gcd
n=len(CT)
res=[]
# decimation
for k in range(1,n):
    if gcd(k,n)!=1: continue
    s=''.join(CT[(i*k)%n] for i in range(n))
    res.append((sc(s),'dec',k,s))
# reverse
res.append((sc(CT),'id',0,CT)); res.append((sc(CT[::-1]),'rev',0,CT[::-1]))
# grid widths: columns read, diagonals
for W in range(2,144):
    H=-(-n//W)
    grid=[CT[i:i+W] for i in range(0,n,W)]
    # column read (handles irregular)
    s=''.join(grid[r][c] for c in range(W) for r in range(len(grid)) if c<len(grid[r]))
    res.append((sc(s),'cols',W,s))
    # Z340-like: dr, dc steps with wrap on full rect only if n%W==0
    if n%W==0:
        for dr in range(0,H):
            for dc in range(0,W):
                seen=set(); out=[]; r=c=0
                ok=True
                for i in range(n):
                    if (r,c) in seen: ok=False;break
                    seen.add((r,c)); out.append(grid[r][c])
                    r=(r+dr)%H; c=(c+dc)%W
                if ok:
                    s=''.join(out); res.append((sc(s),f'diag dr{dr} dc{dc}',W,s))
res.sort(reverse=True)
for x in res[:15]: print(round(x[0],3),x[1],x[2],x[3][:80])
