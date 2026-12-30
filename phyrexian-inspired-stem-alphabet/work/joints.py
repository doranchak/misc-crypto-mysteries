# Detect stem pen-lift joints (jumps / overlapping double runs) and render stem bands with glyph labels.
import cv2, numpy as np, sys, json
S=sys.argv[1]; trans=sys.argv[2]; out=sys.argv[3]
G={}
for ln in open(trans):
    p=ln.split()
    if len(p)<3: continue
    G[(p[0],int(p[1]))]=[(q.rsplit('@',1)[0],int(q.rsplit('@',1)[1])) for q in p[2:]]
res={}
rows=[]
for (tag,l),gl in sorted(G.items()):
    im=cv2.imread('%s/%s_L%02d.png'%(S,tag,l)); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(float)
    H,W=g.shape; c=H//2; bg=np.median(g)
    d=np.clip(bg-g[c-22:c+22]-18,0,None)
    runs=[]
    for x in range(W):
        col=d[:,x]>12
        r=[];y=0
        while y<len(col):
            if col[y]:
                y0=y
                while y<len(col) and col[y]: y+=1
                r.append((y0,y))
            else: y+=1
        r=[(a,b) for a,b in r if 2<=b-a<=12]
        runs.append(r)
    # center line: for columns with exactly one plausible run
    cen=np.full(W,np.nan); dbl=np.zeros(W,bool)
    for x,r in enumerate(runs):
        if len(r)==1: cen[x]=(r[0][0]+r[0][1])/2
        elif len(r)==2 and r[1][0]-r[0][1]>=1 and r[1][1]-r[0][0]<=20: dbl[x]=True
    # jumps: compare median of left window vs right window
    J=[]
    x0=min(x for _,x in gl)-40; x1=max(x for _,x in gl)+40
    for x in range(max(10,x0),min(W-10,x1)):
        L=cen[x-10:x]; R=cen[x:x+10]
        L=L[~np.isnan(L)]; R=R[~np.isnan(R)]
        if len(L)>=4 and len(R)>=4 and abs(np.median(L)-np.median(R))>=2.5: J.append(x)
    # double-run stretches
    D=[x for x in range(W) if dbl[x] and dbl[max(0,x-3):x+4].sum()>=4]
    def clusters(v):
        cl=[]
        for x in v:
            if cl and x-cl[-1][-1]<=12: cl[-1].append(x)
            else: cl.append([x])
        return [int(np.mean(c)) for c in cl]
    jj=clusters(J); dd=clusters(D)
    res['%s_%d'%(tag,l)]={'jump':jj,'double':dd}
    # render
    band=im[c-40:c+40].copy()
    band=cv2.resize(band,None,fx=0.6,fy=1.2)
    for x in jj: cv2.line(band,(int(x*0.6),0),(int(x*0.6),12),(0,0,255),2)
    for x in dd: cv2.line(band,(int(x*0.6),84),(int(x*0.6),96),(255,0,0),2)
    for a,x in gl: cv2.putText(band,a,(int(x*0.6)-4,94),cv2.FONT_HERSHEY_SIMPLEX,0.35,(0,140,0),1)
    cv2.putText(band,'%s L%d'%(tag,l),(2,12),cv2.FONT_HERSHEY_SIMPLEX,0.4,(0,0,0),1)
    rows.append(band)
Wm=max(r.shape[1] for r in rows)
rows=[np.hstack([r,np.full((r.shape[0],Wm-r.shape[1],3),255,np.uint8)]) for r in rows]
for k in range(0,len(rows),7): cv2.imwrite(out.replace('.png','_%d.png'%(k//7)),np.vstack(rows[k:k+7]))
json.dump(res,open(out.replace('.png','.json'),'w'))
for k,v in res.items(): print(k,v)
