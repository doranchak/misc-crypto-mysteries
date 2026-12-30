# Objective oversplit: k-means (k=2) per frequent glyph class on quadrant-mass/extent features.
import cv2, numpy as np, sys, json, collections
S,trans,out=sys.argv[1:4]; K=int(sys.argv[4]) if len(sys.argv)>4 else 2; seed=int(sys.argv[5]) if len(sys.argv)>5 else 0
inst=[];strips={}
for ln in open(trans):
    p=ln.split()
    if len(p)<3: continue
    tag,l=p[0],int(p[1])
    for q in p[2:]:
        a,x=q.rsplit('@',1)
        if a in ('.','o'): continue
        inst.append([tag,l,a,int(x)])
def feat(tag,l,x):
    if (tag,l) not in strips:
        g=cv2.imread('%s/%s_L%02d.png'%(S,tag,l),0).astype(float)
        strips[(tag,l)]=np.clip(np.median(g)-g-25,0,None)
    d=strips[(tag,l)]; H,W=d.shape; c=H//2
    t=d[:, max(0,x-30):x+30].copy()
    t[c-6:c+7,:]=0   # drop stem
    up=t[:c-6]; dn=t[c+7:]
    w=t.shape[1]; h=w//2
    m=[up[:,:h].sum(),up[:,h:].sum(),dn[:,:h].sum(),dn[:,h:].sum()]
    tot=sum(m)+1
    ys=np.where(t.sum(1)>40)[0]
    top=(c-ys.min()) if len(ys) else 0; bot=(ys.max()-c) if len(ys) else 0
    ink=(t>40).sum()
    return [v/tot for v in m]+[top/80,bot/80,ink/1500]
F=np.array([feat(t,l,x) for t,l,a,x in inst])
cls=collections.Counter(a for _,_,a,_ in inst)
lab=[a for _,_,a,_ in inst]
crit=(cv2.TERM_CRITERIA_EPS+cv2.TERM_CRITERIA_MAX_ITER,100,0.01)
cv2.setRNGSeed(seed)
for a,n in cls.items():
    if n<25: continue
    ix=[i for i,v in enumerate(inst) if v[2]==a]
    X=F[ix].astype(np.float32); X=(X-X.mean(0))/(X.std(0)+1e-6)
    _,lb,_=cv2.kmeans(X,K,None,crit,10,cv2.KMEANS_PP_CENTERS)
    for i,b in zip(ix,lb.ravel()): lab[i]=a+'#%d'%b
syms=sorted(set(lab)); idx={s:i+1 for i,s in enumerate(syms)}
open(out,'w').write(' '.join(str(idx[s]) for s in lab)+'\n'); json.dump(syms,open(out+'.syms.json','w'))
json.dump(lab,open(out+'.labels.json','w'))
print(len(syms),'symbols', collections.Counter(lab).most_common(12))
