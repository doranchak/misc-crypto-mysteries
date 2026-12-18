# Generate Sam-style geometric permutations of 286 cells (routes x symmetries x reversal, 2D and 1D decimations)
# in read and write form, for every grid shape of 286. Writes uint16 binary + names.
import sys, numpy as np
from math import gcd
n=286
def base_routes(H,W):
    R={}
    R['rows']=[(r,c) for r in range(H) for c in range(W)]
    R['boustro']=[(r,c if r%2==0 else W-1-c) for r in range(H) for c in range(W)]
    d=[];d2=[];d3=[]
    for s in range(H+W-1):
        cells=[(r,s-r) for r in range(H) if 0<=s-r<W]
        d+=cells; d2+=cells if s%2==0 else cells[::-1]; d3+=cells[::-1]
    R['diag']=d; R['diagzz']=d2; R['diagr']=d3
    sp=[];t,b,l,rr=0,H-1,0,W-1
    while t<=b and l<=rr:
        for c in range(l,rr+1): sp.append((t,c))
        for r in range(t+1,b+1): sp.append((r,rr))
        if t<b:
            for c in range(rr-1,l-1,-1): sp.append((b,c))
        if l<rr:
            for r in range(b-1,t,-1): sp.append((r,l))
        t+=1;b-=1;l+=1;rr-=1
    R['spiral']=sp
    return R
perms={}
def add(name,o):
    o=np.array(o); assert sorted(o.tolist())==list(range(n)), name
    inv=np.empty(n,int); inv[o]=np.arange(n)
    perms.setdefault(tuple(o),name+' read'); perms.setdefault(tuple(inv),name+' write')
shapes=[(11,26),(26,11),(13,22),(22,13),(2,143),(143,2)]
for H,W in shapes:
    for T in (0,1):
        h,w=(W,H) if T else (H,W)
        for name,route in base_routes(h,w).items():
            if T: route=[(c,r) for r,c in route]
            for sn,f in (('id',lambda r,c:(r,c)),('fh',lambda r,c:(r,W-1-c)),('fv',lambda r,c:(H-1-r,c)),('r180',lambda r,c:(H-1-r,W-1-c))):
                idx=[f(r,c)[0]*W+f(r,c)[1] for r,c in route]
                for rev in (0,1):
                    add(f'{H}x{W} T{T} {name} {sn} r{rev}', idx[::-1] if rev else idx)
    for dr in range(H):
        for dc in range(W):
            seen=set(); o=[]
            for i in range(n):
                cell=((dr*i)%H,(dc*i)%W)
                if cell in seen: break
                seen.add(cell); o.append(cell[0]*W+cell[1])
            if len(o)==n: add(f'{H}x{W} dec{dr},{dc}',o)
for k in range(1,n):
    if gcd(k,n)==1: add(f'1Ddec{k}',[(k*i)%n for i in range(n)])
P=np.array(list(perms.keys()),dtype=np.uint16); names=list(perms.values())
P.tofile(sys.argv[1]); open(sys.argv[2],'w').write('\n'.join(names)+'\n')
print(len(P))
