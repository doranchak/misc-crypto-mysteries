import sys,random,math; sys.path.insert(0,'/private/tmp/claude-501/s/845569979731/scratchpad/work')
from score import sc, CT
from multiprocessing import Pool
n=len(CT)
def rails_of(k,off):
    cyc=2*(k-1); return [(k-1)-abs((i+off)%cyc-(k-1)) for i in range(n)]
def redefence_dec(ct,k,off,key):
    r=rails_of(k,off); groups=[[i for i in range(n) if r[i]==j] for j in range(k)]
    pt=['']*n; pos=0
    for j in key:
        for i in groups[j]: pt[i]=ct[pos]; pos+=1
    return ''.join(pt)
def amsco_cells(W,start2):
    # fill row-major alternating 1,2 letters, starting with 1 or 2; returns per-column list of PT index lists
    cells=[]; i=0; t=start2; col=0; row=0
    grid={}
    while i<n:
        L=2 if t else 1; L=min(L,n-i)
        grid.setdefault(col,[]).append(list(range(i,i+L))); i+=L; t=not t
        col+=1
        if col==W: col=0; row+=1; t = (not start2) if row%2 else start2
    return grid
def amsco_dec(ct,W,start2,key):
    g=amsco_cells(W,start2); pt=['']*n; pos=0
    for c in key:
        for cell in g.get(c,[]):
            for i in cell: pt[i]=ct[pos]; pos+=1
    return ''.join(pt)
def anneal(f,W,iters=20000,restarts=5):
    best=(-99,None)
    for _ in range(restarts):
        k=list(range(W)); random.shuffle(k); t=f(k); cur=max(sc(t),sc(t[::-1])); T=0.5
        for it in range(iters):
            k2=k[:]; i,j=random.sample(range(W),2)
            if random.random()<0.5: k2[i],k2[j]=k2[j],k2[i]
            else:
                i,j=min(i,j),max(i,j); k2[i:j+1]=k2[i:j+1][::-1]
            t=f(k2); v=max(sc(t),sc(t[::-1]))
            if v>cur or random.random()<math.exp((v-cur)/T*40): k,cur=k2,v
            T=max(0.02,T*0.9995)
            if cur>best[0]: best=(cur,k[:])
    return best
def job(args):
    typ,W,p=args; random.seed(W*31+p)
    if typ=='redef':
        f=lambda k: redefence_dec(CT,W,p,k)
    else:
        f=lambda k: amsco_dec(CT,W,bool(p),k)
    b=anneal(f,W, iters=6000 if typ=='redef' else 15000, restarts=3)
    return (round(b[0],3),typ,W,p,f(b[1])[:70])
if __name__=='__main__':
    jobs=[('amsco',W,p) for W in range(3,16) for p in (0,1)]+[('redef',k,o) for k in range(3,13) for o in range(0,2*(k-1),max(1,(k-1)//2))]
    with Pool(6) as pool:
        res=pool.map(job,jobs)
    res.sort(reverse=True)
    for r in res[:12]: print(r)
