import sys
sys.path.insert(0,'/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/work')
from qg import score
L1="QDYGDUETYBKQIJDNQKVIEAUJOK";L2="EECDRTEACOTOACSUNNAUTTRLOOSEUSXFCNSYHTEEYTCTAO";L3="TVAOMNUSEHTPEENHEETSSWTRUNGEGHIWEDLETOOISOAOCL"
def base_routes(R,C):
    rt={}
    rt['rows']=[(r,c) for r in range(R) for c in range(C)]
    rt['snakerows']=[(r,c if r%2==0 else C-1-c) for r in range(R) for c in range(C)]
    rt['cols']=[(r,c) for c in range(C) for r in range(R)]
    rt['snakecols']=[(r if c%2==0 else R-1-r,c) for c in range(C) for r in range(R)]
    # spiral clockwise from top-left
    sp=[];top,bot,left,right=0,R-1,0,C-1
    while top<=bot and left<=right:
        for c in range(left,right+1): sp.append((top,c))
        for r in range(top+1,bot+1): sp.append((r,right))
        if top<bot:
            for c in range(right-1,left-1,-1): sp.append((bot,c))
        if left<right:
            for r in range(bot-1,top,-1): sp.append((r,left))
        top+=1;bot-=1;left+=1;right-=1
    rt['spiral']=sp
    # spiral counterclockwise from top-left (down first)
    sp=[];top,bot,left,right=0,R-1,0,C-1
    while top<=bot and left<=right:
        for r in range(top,bot+1): sp.append((r,left))
        for c in range(left+1,right+1): sp.append((bot,c))
        if left<right:
            for r in range(bot-1,top-1,-1): sp.append((r,right))
        if top<bot:
            for c in range(right-1,left,-1): sp.append((top,c))
        top+=1;bot-=1;left+=1;right-=1
    rt['spiralccw']=sp
    d=[];ds=[]
    for s in range(R+C-1):
        cells=[(r,s-r) for r in range(R) if 0<=s-r<C]
        d+=cells; ds+=cells if s%2==0 else cells[::-1]
    rt['diag']=d; rt['diagsnake']=ds
    return rt
def all_routes(R,C):
    out={}
    for name,rt in base_routes(R,C).items():
        assert len(set(rt))==R*C,(name,R,C)
        for fh in (0,1):
            for fv in (0,1):
                r2=[((R-1-r) if fv else r,(C-1-c) if fh else c) for r,c in rt]
                out[f'{name}{"H" if fh else ""}{"V" if fv else ""}']=r2
                out[f'{name}{"H" if fh else ""}{"V" if fv else ""}rev']=r2[::-1]
    # dedupe
    seen={};res={}
    for k,v in out.items():
        t=tuple(v)
        if t not in seen: seen[t]=k;res[k]=v
    return res
def decrypt(c,R,C,W,Rd):
    n=len(c)
    filled=set(W[:n])
    rd=[x for x in Rd if x in filled]
    pos={cell:k for k,cell in enumerate(rd)}
    return ''.join(c[pos[W[j]]] for j in range(n))
texts={'L2':L2,'L3':L3,'L23':L2+L3,'L32':L3+L2,'ALL':L1+L2+L3}
res=[]
for name,t in texts.items():
    n=len(t)
    for R in range(2,n):
        for C in range(2,n):
            if R*C<n or R*C-n>=max(R,C) : continue
            if R*C-n>0 and R*C-n>=min(R,C)+0 and R*C-n>=C: continue
            rts=all_routes(R,C)
            for wn,W in rts.items():
                for rn,Rd in rts.items():
                    if wn==rn: continue
                    p=decrypt(t,R,C,W,Rd)
                    res.append((score(p)/(n-3),name,R,C,wn,rn,p))
res.sort(reverse=True)
with open('/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/results/routes.txt','w') as f:
    for r in res[:400]: f.write(f'{r[0]:.3f} {r[1]} {r[2]}x{r[3]} W={r[4]} R={r[5]} {r[6]}\n')
print(len(res))
for r in res[:15]: print(f'{r[0]:.3f} {r[1]} {r[2]}x{r[3]} W={r[4]} R={r[5]}')
