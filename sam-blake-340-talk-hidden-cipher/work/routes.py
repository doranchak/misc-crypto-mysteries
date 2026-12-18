import sys; sys.path.insert(0,'.')
from score import sc, CT
n=len(CT)
def base_routes(H,W):
    R={}
    R['rows']=[(r,c) for r in range(H) for c in range(W)]
    R['boustro']=[(r,c if r%2==0 else W-1-c) for r in range(H) for c in range(W)]
    d=[];d2=[]
    for s in range(H+W-1):
        cells=[(r,s-r) for r in range(H) if 0<=s-r<W]
        d+=cells; d2+=cells if s%2==0 else cells[::-1]
    R['diag']=d; R['diagzz']=d2
    # spiral inward clockwise from top-left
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
def syms(H,W,route):
    # 8 symmetries mapping route coords in an HxW (or WxH) frame into HxW grid
    out={}
    out['id']=route
    out['fliph']=[(r,W-1-c) for r,c in route]
    out['flipv']=[(H-1-r,c) for r,c in route]
    out['rot180']=[(H-1-r,W-1-c) for r,c in route]
    return out
res=[]
for W in range(2,144):
    if n%W: continue
    H=n//W
    for frameT in (False,True):
        h,w=(W,H) if frameT else (H,W)
        for name,route in base_routes(h,w).items():
            if frameT: route=[(c,r) for r,c in route]  # transpose into HxW
            for sn,rt in syms(H,W,route).items():
                idx=[r*W+c for r,c in rt]
                assert sorted(idx)==list(range(n))
                for rev in (False,True):
                    ii=idx[::-1] if rev else idx
                    p1=''.join(CT[i] for i in ii)          # read along route
                    p2=['']*n
                    for k,i in enumerate(ii): p2[i]=CT[k]
                    p2=''.join(p2)                           # write along route, read rows
                    tag=f'{H}x{W} T{int(frameT)} {name} {sn} rev{int(rev)}'
                    res.append((sc(p1),'read '+tag,p1)); res.append((sc(p2),'write '+tag,p2))
res.sort(reverse=True)
for r in res[:12]: print(round(r[0],3),r[1],r[2][:80])
