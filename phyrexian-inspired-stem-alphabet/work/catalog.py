import cv2, numpy as np, sys, collections, os
S=sys.argv[1]; trans=sys.argv[2]; outdir=sys.argv[3]; os.makedirs(outdir,exist_ok=True)
inst=collections.defaultdict(list)
strips={}
for ln in open(trans):
    p=ln.split()
    if len(p)<3: continue
    tag,l=p[0],int(p[1])
    if (tag,l) not in strips: strips[(tag,l)]=cv2.imread('%s/%s_L%02d.png'%(S,tag,l))
    for i,q in enumerate(p[2:]):
        a,x=q.rsplit('@',1); inst[a].append((tag,l,int(x),i))
W,Hh=110,170
def safe(a): return {'|/':'bar_slash','|\\':'bar_bslash','\\|':'bslash_bar','/|':'slash_bar','|':'bar','/':'slash','\\':'bslash','<':'lt','>':'gt','[':'box','(':'lparen',')':'rparen','.':'dot','o':'circ','|_':'barbot','O':'Oslash','X':'X','Y':'Y'}.get(a,'g_'+a)
for a,L in inst.items():
    tiles=[]
    for tag,l,x,i in L:
        s=strips[(tag,l)]
        x0=max(0,x-W//2); t=s[25:25+Hh, x0:x0+W].copy()
        if t.shape[1]<W: t=np.hstack([t,np.full((t.shape[0],W-t.shape[1],3),255,np.uint8)])
        cv2.line(t,(W//2,0),(W//2,6),(0,0,255),2)
        cv2.putText(t,'%s%d.%d'%(tag[1],l,i),(2,Hh-4),cv2.FONT_HERSHEY_SIMPLEX,0.38,(0,0,255),1)
        tiles.append(t)
    per=12
    rows=[]
    for k in range(0,len(tiles),per):
        r=tiles[k:k+per]
        while len(r)<per: r.append(np.full((Hh,W,3),255,np.uint8))
        rows.append(np.hstack(r))
    cv2.imwrite('%s/%s.png'%(outdir,safe(a)),np.vstack(rows))
    print(a,len(L))
