import cv2, numpy as np, sys, json
S=sys.argv[1]; trans=sys.argv[2]
res={}
for ln in open(trans):
    p=ln.split()
    if len(p)<3: continue
    tag,l=p[0],int(p[1])
    toks=[(a,int(x)) for a,x in (q.rsplit('@',1) for q in p[2:])]
    im=cv2.imread('%s/%s_L%02d.png'%(S,tag,l))
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(int)
    hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
    bg=np.median(g)
    dark=(g<bg-45)&(hsv[:,:,1]<90)
    H=g.shape[0]; c=H//2
    # find stem row precisely: row with max dark count near center
    rows=dark[c-20:c+20].sum(1); sr=c-20+int(np.argmax(rows))
    m=dark.copy(); m[sr-7:sr+8,:]=False
    m[:15]=False; m[-15:]=False
    prof=m.sum(0)
    ink=prof>=2
    # smooth tiny holes
    ink=np.convolve(ink.astype(int),np.ones(5,int),'same')>0
    # runs of no ink
    runs=[];x=0;W=len(ink)
    while x<W:
        if not ink[x]:
            s=x
            while x<W and not ink[x]: x+=1
            runs.append((s,x))
        else: x+=1
    res['%s %d'%(tag,l)]=dict(runs=[r for r in runs if r[1]-r[0]>=8],stem=int(sr))
json.dump(res,open('gaps.json','w'))
# report gaps between consecutive glyphs
allg=[]
for ln in open(trans):
    p=ln.split()
    if len(p)<3: continue
    key=p[0]+' '+p[1]; runs=res[key]['runs']
    toks=[(a,int(x)) for a,x in (q.rsplit('@',1) for q in p[2:])]
    out=[]
    for (a,xa),(b,xb) in zip(toks,toks[1:]):
        # largest blank run strictly between centers
        best=0
        for s,e in runs:
            lo,hi=max(s,xa),min(e,xb)
            if hi>lo: best=max(best,hi-lo)
        allg.append(best); out.append(best)
    print(key, ' '.join('%s%s'%(a, (' |%d| '%gp if gp>=1 else ' ')) for (a,_),gp in zip(toks,out+[0])))
import collections
h=collections.Counter(min(g//5*5,100) for g in allg)
print(sorted(h.items()))
