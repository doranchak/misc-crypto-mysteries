import numpy as np, itertools
import os; R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','')
q=np.load(R+'decote-it-please-initials/work/quad_en.npy').reshape(26,26,26,26)
def sc(s):
    x=[ord(c)-65 for c in s]; return float(np.mean([q[tuple(x[i:i+4])] for i in range(len(x)-3)]))
L="OFOCOHRUC WTLHSLIAL AROHLWSDE HTEESDSAS ETRHUAERP DNMDAIEGN SBBALECEP EEODHUADL HSSSEAFLE".split()
Rr="NIDDHITEB NNEAYHUOW BHPUOATTS EEVRIEALH ELNTIGHHW OLELOHGNT".split()
def grid(bl,w):
    return [''.join(bl[r*w+c][3*k:3*k+3] for c in range(w)) for r in range(3) for k in range(3)]
def orient(g):
    out=[]
    for t in (0,1):
        h=[''.join(r) for r in zip(*g)] if t else list(g)
        for a in (0,1):
            for b in (0,1):
                x=h[::-1] if a else h; out.append(((t,a,b),[r[::-1] if b else r for r in x]))
    return out
def routes(g):
    H,Wd=len(g),len(g[0]); y={}
    y['rows']=''.join(g); y['boust']=''.join(r if i%2==0 else r[::-1] for i,r in enumerate(g))
    d={}
    for i in range(H):
        for j in range(Wd): d.setdefault(i+j,[]).append(g[i][j])
    y['diag']=''.join(''.join(d[k]) for k in sorted(d)); y['zig']=''.join(''.join(d[k][::(-1)**k]) for k in sorted(d))
    s=[];a=[list(r) for r in g]
    while a:
        s+=a.pop(0); a=[list(r) for r in zip(*a)][::-1]
    y['spiral']=''.join(s); y['spiral-out']=y['spiral'][::-1]
    f=y['rows'];n=len(f)
    for k in range(2,n):
        if np.gcd(k,n)==1: y['step%d'%k]=''.join(f[(i*k)%n] for i in range(n))
        y['skip%d'%k]=''.join(f[i::k][0:0] or ''.join(f[j::k]) for j,i in [(j,0) for j in range(k)])
    return y
res=[]
for nm,g in (('L',grid(L,3)),('R',grid(Rr,2)),('L-blocks',L),('R-blocks',Rr)):
    for o,h in orient(g):
        for k,s in routes(h).items(): res.append((sc(s),nm,o,k,s))
res.sort(reverse=True); print(len(res),'routes'); 
for r in res[:8]: print('%.3f'%r[0],*r[1:4],r[4][:30])
