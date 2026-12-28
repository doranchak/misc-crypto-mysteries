import sys,json,numpy as np,collections
S=json.load(open(sys.argv[1])); x0,y0,h=map(float,sys.argv[2:5])
a=2*h/np.sqrt(3)
# need line base point: recompute same as endpoints.py: base = first vertex in sorted list along d among generated set. Instead store via recomputation
dirs={90:np.array([0,1.0]),30:np.array([np.sqrt(3)/2,-0.5]),150:np.array([np.sqrt(3)/2,0.5])}
bases={}
for th,d in dirs.items():
    n=np.array([-d[1],d[0]]); lines=collections.defaultdict(list)
    for k in range(-30,60):
        for m in range(-30,60):
            x=x0+k*h; y=y0+m*a+(k%2)*a/2
            lines[round((x*n[0]+y*n[1])/h)].append((x,y))
    for c,pts in lines.items():
        pts.sort(key=lambda p:p[0]*d[0]+p[1]*d[1]); bases[(th,c)]=np.array(pts[0])
P=[]
for s in S:
    b=bases[(s['th'],s['line'])]; d=dirs[s['th']]
    for u,cl in ((s['s2'],s['cs']),(s['e2'],s['ce'])):
        if not cl: P.append(tuple(np.round(b+u*a*d,1)))
P=np.array(P)
# cluster unique points
U=[]
for p in P:
    if not any(np.hypot(*(p-q))<4 for q in U): U.append(p)
U=np.array(U); print('unique endpoints',len(U))
# nearest-neighbour difference vectors
D=collections.Counter()
for p in U:
    d=U-p; r=np.hypot(d[:,0],d[:,1]); 
    for q in d[(r>1)&(r<70)]:
        D[(int(round(q[0]/h*2)),int(round(q[1]/(a/2))))]+=1
print(sorted(D.items(),key=lambda t:-t[1])[:16])
np.save('results/endpoints_orig.npy',U)
