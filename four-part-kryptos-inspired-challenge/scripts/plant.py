import sys, random
sys.path.insert(0,'.')
from data import ALPHA
def n2u(n): return 39 if n==39 else (8*n+1)%39
def tok(u):
    if u==0: return "04"
    r,c=u%10,u//10; return str(r)+(str(c) if c else "")
def spiral(W=5,H=8):
    seen,order,r,c=set(),[],0,0; dirs,di=[(1,0),(0,1),(-1,0),(0,-1)],0
    for _ in range(W*H):
        order.append(r*W+c); seen.add((r,c))
        for _ in range(2):
            dr,dc=dirs[di%4]; nr,nc=r+dr,c+dc
            if 0<=nr<H and 0<=nc<W and (nr,nc) not in seen: break
            di+=1
        r,c=nr,nc
    return order
SP=spiral()
def encode(pt,key="SIMPLE",rev=1,kdom=0,ph=0,spon=1):
    N=len(pt); n=[ALPHA.index(ch) for ch in pt]
    if kdom==1:
        u=[(n2u(x)+ALPHA.index(key[(p+ph)%len(key)]))%40 for p,x in enumerate(n)]
        t=list(u) if not spon else [None]*N
        for b in range(N//40 if spon else 0):
            for k in range(40): t[b*40+SP[k]]=u[b*40+k]
    else:
        c=list(n) if not spon else [None]*N
        for b in range(N//40 if spon else 0):
            for k in range(40): c[b*40+SP[k]]=n[b*40+k]
        t=[(n2u(x)+ALPHA.index(key[(j+ph)%len(key)]))%40 for j,x in enumerate(c)]
    toks=[tok(x) for x in t]
    if rev: toks=toks[::-1]
    return "".join(toks)
if __name__=="__main__":
    pt=open(sys.argv[1]).read().strip()
    print(encode(pt,sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])))
