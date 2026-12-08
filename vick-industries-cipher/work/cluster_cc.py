import numpy as np, pickle, collections, time
ccs=pickle.load(open('work/ccs.pkl','rb'))
def bm(d):
    h,w=d['shape']; return np.unpackbits(d['bm'])[:h*w].reshape(h,w).astype(bool)
P=8
def pad(m,H,W):
    out=np.zeros((H+2*P,W+2*P),bool); out[P:P+m.shape[0],P:P+m.shape[1]]=m; return out
reps=[]  # (h,w,area,bitmap)
assign=[]
t=time.time()
for i,d in enumerate(ccs):
    m=bm(d); h,w=m.shape; a=d['area']
    best=None
    for ri,(rh,rw,ra,rm) in enumerate(reps):
        if abs(rh-h)>4 or abs(rw-w)>4 or abs(ra-a)>0.12*max(a,ra): continue
        H=max(h,rh);W=max(w,rw)
        A=pad(m,H,W)
        bestx=1e9
        for dy in range(-3,4):
            for dx in range(-3,4):
                B=np.zeros_like(A); B[P+dy:P+dy+rh,P+dx:P+dx+rw]=rm
                x=np.count_nonzero(A^B)
                if x<bestx: bestx=x
        r=bestx/max(a,ra)
        if r<0.10 and (best is None or r<best[1]): best=(ri,r)
    if best is None:
        reps.append((h,w,a,m)); assign.append(len(reps)-1)
    else: assign.append(best[0])
print(len(reps),time.time()-t)
for d,a in zip(ccs,assign): d['cl']=a
pickle.dump((ccs,[(r[0],r[1],r[2],np.packbits(r[3],axis=None)) for r in reps]),open('work/ccs_cl.pkl','wb'))
c=collections.Counter(assign)
print(c.most_common(60))
print('singletons',sum(1 for k,v in c.items() if v==1))
