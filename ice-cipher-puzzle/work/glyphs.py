import sys,json,numpy as np
sys.path.insert(0,'work'); from axial import to_axial; from ridge import load, ridges
img,lj,L,tag=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4]
E=json.load(open(lj)); lay=to_axial(E,L)
I=load(img); R=ridges(I)
u=np.array([0,L]); v=np.array([L*np.sqrt(3)/2,-L/2])
# ray directions in order starting at 'up' going clockwise: up(-u), up-right(v), down-right(v+u), down(u), down-left(-v), up-left(-v-u)
rays=[(-u,90),(v,30),(v+u,150),(u,90),(-v,30),(-v-u,150)]
G=[]
for c,(o,res) in lay.items():
    best=None
    for oi in range(2):
        for oj in range(2):
            ok=sum(1 for A,B,cl in res if ((A[0]-oi)%2==0 and (A[1]-oj)%2==0) or ((B[0]-oi)%2==0 and (B[1]-oj)%2==0))
            if best is None or ok>best[0]: best=(ok,oi,oj)
    _,oi,oj=best
    for i in range(-40,41):
        for j in range(-40,41):
            if (i-oi)%2 or (j-oj)%2: continue
            p=o+i*v+j*u
            if not (28-L<p[0]<826+L and 28-L<p[1]<826+L): continue
            vals=[]; vis=[]
            for d,th in rays:
                ts=np.linspace(0.2,0.8,9); pts=[p+t*d for t in ts]
                inside=[29<q[0]<825 and 29<q[1]<825 for q in pts]
                vv=[R[th][int(round(q[1])),int(round(q[0]))] for q,ins in zip(pts,inside) if ins]
                vals.append(float(np.median(vv)) if len(vv)>=3 else None)
            G.append(dict(layer=c,i=i,j=j,x=float(p[0]),y=float(p[1]),vals=vals))
json.dump(G,open(f'results/glyphs_{tag}.json','w'))
allv=[x for g in G for x in g['vals'] if x is not None]
h,b=np.histogram(allv,bins=24,range=(-30,150)); print(' '.join(f'{lo:.0f}:{c}' for c,lo in zip(h,b)))
print('centers',len(G),'fully visible',sum(1 for g in G if None not in g['vals']))
