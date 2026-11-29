import numpy as np, json, math
SEGS = json.load(open('lsd_segs.json'))
P = np.array([[s[0],s[1],s[2],s[3]] for s in SEGS],float)   # x1 y1 x2 y2
PL = np.hypot(P[:,2]-P[:,0],P[:,3]-P[:,1])
PM = np.c_[(P[:,0]+P[:,2])/2,(P[:,1]+P[:,3])/2]
PU = np.c_[(P[:,2]-P[:,0])/PL,(P[:,3]-P[:,1])/PL]
SLOT = {
 'U1':((-1,0),(0,1)), 'U2':((1,0),(0,1)), 'U3':((-1,1),(0,1)), 'U4':((1,1),(0,1)),
 'U5':((-1,2),(0,1)), 'U6':((0,2),(0,1)), 'U7':((1,2),(0,1)),
 'L1':((-1,2),(0,3)), 'L2':((0,2),(0,3)), 'L3':((1,2),(0,3)), 'L4':((-1,3),(0,3)),
 'L5':((1,3),(0,3)), 'L6':((-1,4),(0,3)), 'L7':((1,4),(0,3)),
}
NAMES=list(SLOT)
def slot_pts(name,C,y2,uy,xo):
    (xa,la),(xb,lb)=SLOT[name]
    return np.array([C+xa*xo, y2+(la-2)*uy]), np.array([C+xb*xo, y2+(lb-2)*uy])
def match_piece_slot(idx, A, B, perp=12.0, angtol=0.36):
    """return covered interval (t1,t2) on slot AB for pieces idx (array), mask of matching pieces"""
    d = B-A; Ls=np.hypot(*d); ds=d/Ls
    pu = PU[idx]; 
    cross = np.abs(pu[:,0]*ds[1]-pu[:,1]*ds[0])
    p1 = P[idx,:2]; p2 = P[idx,2:]
    n = np.array([-ds[1],ds[0]])
    dist1 = np.abs((p1-A)@n); dist2=np.abs((p2-A)@n)
    ok = (cross<=angtol)&(dist1<=perp+4)&(dist2<=perp+4)&((dist1+dist2)/2<=perp)
    t1 = ((p1-A)@ds)/Ls; t2=((p2-A)@ds)/Ls
    return ok, np.minimum(t1,t2), np.maximum(t1,t2), Ls
def eval_glyph(C,y2,uy,xo, thr=0.5, detail=False):
    # candidate pieces: midpoint within box
    box = (PM[:,0]>C-xo-60)&(PM[:,0]<C+xo+60)&(PM[:,1]>y2-2*uy-30)&(PM[:,1]<y2+2*uy+30)
    # also include pieces whose endpoints lie within (long pieces)
    idx = np.nonzero(box)[0]
    # include long pieces overlapping the box
    near = np.nonzero(((np.minimum(P[:,0],P[:,2])<C+xo+30)&(np.maximum(P[:,0],P[:,2])>C-xo-30)&
                       (np.minimum(P[:,1],P[:,3])<y2+2*uy+20)&(np.maximum(P[:,1],P[:,3])>y2-2*uy-20)))[0]
    idx = np.union1d(idx,near)
    on={}; E=0.0; matched_len = np.zeros(len(idx))
    if len(idx)==0: return (0,{},0,0) if not detail else (0,{},0,0,[])
    used_pieces=[]
    for name in NAMES:
        A,B = slot_pts(name,C,y2,uy,xo)
        ok,t1,t2,Ls = match_piece_slot(idx,A,B)
        if not ok.any(): continue
        # union of intervals clipped to [0,1]
        iv = sorted((max(0,a),min(1,b)) for a,b,o in zip(t1,t2,ok) if o and min(1,b)>max(0,a))
        cov=0.0; cur=None
        for a,b in iv:
            if cur is None: cur=[a,b]
            elif a<=cur[1]+0.08: cur[1]=max(cur[1],b)
            else: cov+=cur[1]-cur[0]; cur=[a,b]
        if cur: cov+=cur[1]-cur[0]
        if cov>=thr:
            on[name]=round(cov,2); E+=cov*Ls
            for k,(o,a,b) in enumerate(zip(ok,t1,t2)):
                if o: matched_len[k]+=max(0,min(1,b)-max(0,a))*Ls
    # unmatched inside box: piece length (clipped in x) minus matched
    U=0.0
    for k,i in enumerate(idx):
        x1,y1,x2,y2_=P[i]
        # clip to x-range of the glyph box
        lo=C-xo-35; hi=C+xo+35
        tx=[ (lo-x1)/(x2-x1) if x2!=x1 else None, (hi-x1)/(x2-x1) if x2!=x1 else None]
        if x2==x1:
            inside = lo<=x1<=hi; frac=1.0 if inside else 0.0
        else:
            ta,tb = sorted(tx); frac = max(0,min(1,tb)-max(0,ta))
        # require vertical overlap too
        ymid=(y1+y2_)/2
        if not (y2-2*uy-25 <= ymid <= y2+2*uy+25): frac=0
        U += max(0, PL[i]*frac - matched_len[k])
    score = E - 0.9*U
    if detail: return score,on,E,U,idx
    return score,on,E,U
if __name__=='__main__':
    print(eval_glyph(125,141,49,48))
