import numpy as np, pickle, collections
from PIL import Image
ccs,reps=pickle.load(open('work/ccs_cl.pkl','rb'))
G=pickle.load(open('work/groups2.pkl','rb'))['groups']
pages={p:(np.array(Image.open(f'source/P{p:02d}.jpg').convert('L'))<128) for p in range(1,15)}
groups=[list(g) for g in G.values()]
def bbox(g):
    return (min(ccs[i]['y0'] for i in g),max(ccs[i]['y1'] for i in g),min(ccs[i]['x0'] for i in g),max(ccs[i]['x1'] for i in g))
def mask(g):
    y0,y1,x0,x1=bbox(g); m=np.zeros((y1-y0,x1-x0),bool)
    for i in g:
        d=ccs[i]; h,w=d['shape']; bm=np.unpackbits(d['bm'])[:h*w].reshape(h,w).astype(bool)
        m[d['y0']-y0:d['y1']-y0,d['x0']-x0:d['x1']-x0]|=bm
    return m
P=6
def match(m,R):
    h,w=m.shape;a=int(m.sum());best=None
    for ri,(rh,rw,ra,rm) in enumerate(R):
        if abs(rh-h)>5 or abs(rw-w)>5 or abs(ra-a)>0.12*max(a,ra): continue
        H=max(h,rh)+2*P;W=max(w,rw)+2*P
        A=np.zeros((H,W),bool);A[P:P+h,P:P+w]=m;bx=1e9
        for dy in range(-3,4):
            for dx in range(-3,4):
                B=np.zeros((H,W),bool);B[P+dy:P+dy+rh,P+dx:P+dx+rw]=rm
                bx=min(bx,np.count_nonzero(A^B))
        r=bx/max(a,ra)
        if r<0.12 and (best is None or r<best[1]): best=(ri,r)
    return best
def cluster(groups):
    R=[];ass=[]
    for g in groups:
        m=mask(g);b=match(m,R)
        if b is None: R.append((m.shape[0],m.shape[1],int(m.sum()),m));ass.append(len(R)-1)
        else: ass.append(b[0])
    return R,ass
# step 1: split tall groups (height>300) by row gaps among own CCs
new=[]
for g in groups:
    y0,y1,x0,x1=bbox(g)
    if y1-y0>290:
        # sort ccs by y and split where gap between union intervals > 8
        L=sorted(g,key=lambda i:ccs[i]['y0']); cur=[L[0]]; ymax=ccs[L[0]]['y1']
        for i in L[1:]:
            if ccs[i]['y0']>ymax+8: new.append(cur);cur=[i]
            else: cur.append(i)
            ymax=max(ymax,ccs[i]['y1'])
        new.append(cur)
    else: new.append(g)
groups=new
for it in range(3):
    R,ass=cluster(groups)
    cnt=collections.Counter(ass)
    good=[(k,R[k]) for k in cnt if cnt[k]>=3]
    goodR=[r for k,r in good]
    rare=[gi for gi,g in enumerate(groups) if cnt[ass[gi]]<=2 or (R[ass[gi]][2]<500 and R[ass[gi]][0]<30)]
    print('iter',it,'groups',len(groups),'types',len(R),'rare',len(rare))
    merged=set();changes=0
    for gi in rare:
        if gi in merged: continue
        g=groups[gi]; p=ccs[g[0]]['page']; b=bbox(g)
        cands=[]
        for gj,h in enumerate(groups):
            if gj==gi or gj in merged or ccs[h[0]]['page']!=p: continue
            c=bbox(h)
            gy=max(0,max(b[0],c[0])-min(b[1],c[1])); gx=max(0,max(b[2],c[2])-min(b[3],c[3]))
            if max(gx,gy)<=45: cands.append((max(gx,gy),gj))
        cands.sort()
        for d,gj in cands:
            m=mask(g+groups[gj]); bm=match(m,goodR)
            if bm is not None:
                groups[gj]=groups[gj]+g; merged.add(gi); changes+=1; break
    groups=[g for gi,g in enumerate(groups) if gi not in merged]
    print('  merged',changes)
    if changes==0: break
pickle.dump(dict(groups={i:g for i,g in enumerate(groups)}),open('work/groups3.pkl','wb'))

# step 3: unconditional merge of dot-only / tiny fragment groups into nearest group
def is_frag(g):
    y0,y1,x0,x1=bbox(g); a=sum(ccs[i]['area'] for i in g)
    return all(ccs[i]['cl']==1 for i in g) or (a<450)
changed=True
while changed:
    changed=False
    for gi,g in enumerate(groups):
        if not g or not is_frag(g): continue
        p=ccs[g[0]]['page'];b=bbox(g);best=None
        for gj,h in enumerate(groups):
            if gj==gi or not h or ccs[h[0]]['page']!=p or is_frag(h): continue
            c=bbox(h)
            gy=max(0,max(b[0],c[0])-min(b[1],c[1])); gx=max(0,max(b[2],c[2])-min(b[3],c[3]))
            d=max(gx,gy)
            if d<=40 and (best is None or d<best[0]): best=(d,gj)
        if best:
            groups[best[1]]=groups[best[1]]+g; groups[gi]=[]; changed=True
groups=[g for g in groups if g]
print('after frag merge',len(groups))
pickle.dump(dict(groups={i:g for i,g in enumerate(groups)}),open('work/groups3.pkl','wb'))
