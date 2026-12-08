import numpy as np, pickle, collections, sys
from PIL import Image, ImageDraw
ccs,reps=pickle.load(open('work/ccs_cl.pkl','rb'))
G=pickle.load(open(sys.argv[1],'rb'))['groups']
pages={p:(np.array(Image.open(f'source/P{p:02d}.jpg').convert('L'))<128) for p in range(1,15)}
items=[]
for gid,g in G.items():
    p=ccs[g[0]]['page']
    y0=min(ccs[i]['y0'] for i in g);y1=max(ccs[i]['y1'] for i in g)
    x0=min(ccs[i]['x0'] for i in g);x1=max(ccs[i]['x1'] for i in g)
    m=pages[p][y0:y1,x0:x1].copy()
    items.append(dict(gid=gid,page=p,y0=y0,y1=y1,x0=x0,x1=x1,m=m,a=int(m.sum()),n=len(g)))
P=6
reps2=[];assign=[]
for it in items:
    m=it['m'];h,w=m.shape;a=it['a'];best=None
    for ri,(rh,rw,ra,rm) in enumerate(reps2):
        if abs(rh-h)>5 or abs(rw-w)>5 or abs(ra-a)>0.12*max(a,ra): continue
        H=max(h,rh)+2*P;W=max(w,rw)+2*P
        A=np.zeros((H,W),bool);A[P:P+h,P:P+w]=m
        bx=1e9
        for dy in range(-3,4):
            for dx in range(-3,4):
                B=np.zeros((H,W),bool);B[P+dy:P+dy+rh,P+dx:P+dx+rw]=rm
                x=np.count_nonzero(A^B); bx=min(bx,x)
        r=bx/max(a,ra)
        if r<0.12 and (best is None or r<best[1]): best=(ri,r)
    if best is None: reps2.append((h,w,a,m));assign.append(len(reps2)-1)
    else: assign.append(best[0])
for it,a in zip(items,assign): it['t']=a
c=collections.Counter(assign)
print('types',len(reps2),'singletons',sum(1 for v in c.values() if v==1))
print(c.most_common(40))
pickle.dump(dict(items=items,reps=reps2),open(sys.argv[2],'wb'))
# montage
order=[k for k,v in c.most_common()]
S=120;cols=18;rows=(len(order)+cols-1)//cols
M=Image.new('L',(cols*S,rows*(S+14)),255);dr=ImageDraw.Draw(M)
for i,k in enumerate(order):
    h,w,a,m=reps2[k]; im=Image.fromarray(((1-m)*255).astype(np.uint8))
    sc=min(0.4,(S-8)/max(h,w))
    im=im.resize((max(1,int(w*sc)),max(1,int(h*sc))))
    x=(i%cols)*S;y=(i//cols)*(S+14)
    M.paste(im,(x+4,y+14)); dr.text((x+2,y),f'{k}:{c[k]}',fill=0)
M.save(sys.argv[3]);print(M.size)
