import sys, json, numpy as np, cv2, collections
sys.path.insert(0,'work')
from ridge import load, ridges
path=sys.argv[1]; x0=float(sys.argv[2]); y0=float(sys.argv[3]); h=float(sys.argv[4]); out=sys.argv[5]
I=load(path); R=ridges(I); a=2*h/np.sqrt(3)
dirs={90:np.array([0,1.0]),30:np.array([np.sqrt(3)/2,-0.5]),150:np.array([np.sqrt(3)/2,0.5])}
segs=[]
fr=[]
for th,d in dirs.items():
    # lines: through vertices (x0+k h, y0 + m a + (k%2) a/2); param each line by a base vertex
    bases=set()
    for k in range(-30,60):
        for m in range(-30,60):
            x=x0+k*h; y=y0+m*a+(k%2)*a/2
            # canonical base: move back along -d until outside frame
            bases.add((round(x,1),round(y,1)))
    # group vertices by line: project onto normal
    n=np.array([-d[1],d[0]])
    lines=collections.defaultdict(list)
    for (x,y) in bases:
        c=round((x*n[0]+y*n[1])/h)  # integer line id
        lines[c].append((x,y))
    for c,pts in lines.items():
        pts.sort(key=lambda p:p[0]*d[0]+p[1]*d[1])
        p0=np.array(pts[0]); 
        # sample along line from p0 in steps of 1px
        L=int(((np.array(pts[-1])-p0)@d))
        ts=np.arange(0,L,1.0)
        P=p0[None,:]+ts[:,None]*d[None,:]
        ok=(P[:,0]>31)&(P[:,0]<823)&(P[:,1]>31)&(P[:,1]<823)
        if ok.sum()<20: continue
        v=np.full(len(ts),np.nan)
        v[ok]=R[th][np.round(P[ok,1]).astype(int),np.round(P[ok,0]).astype(int)]
        on=(v>25)
        # smooth small gaps (crossings fine)
        idx=np.where(ok)[0]
        i0,i1=idx[0],idx[-1]
        on=on[i0:i1+1]; tt=ts[i0:i1+1]
        # runs
        b=np.diff(np.concatenate([[0],on.astype(int),[0]]))
        st=np.where(b==1)[0]; en=np.where(b==-1)[0]
        for s,e in zip(st,en):
            if e-s<8: continue
            # position in units of a from p0 (a vertex)
            us=tt[s]/a; ue=(tt[e-1])/a
            clip_s = s==0; clip_e = e==len(on)
            segs.append(dict(th=th,line=int(c),us=float(us),ue=float(ue),cs=bool(clip_s),ce=bool(clip_e)))
            if not clip_s: fr.append(us%1)
            if not clip_e: fr.append(ue%1)
json.dump(segs,open(out,'w'))
fr=np.array(fr)
h_,b_=np.histogram(fr,bins=20,range=(0,1))
print(' '.join(f'{lo:.2f}:{c}' for c,lo in zip(h_,b_)))
L=[s['ue']-s['us'] for s in segs if not s['cs'] and not s['ce']]
h2,b2=np.histogram(L,bins=40,range=(0,10))
print(' '.join(f'{lo:.2f}:{c}' for c,lo in zip(h2,b2) if c))
