# Enlarged catalog of one glyph class: tiles WxH around each instance, scaled.
import cv2, numpy as np, sys
S,trans,cls,out=sys.argv[1:5]; sc=float(sys.argv[5]) if len(sys.argv)>5 else 2.5
W,Hh,y0=int(sys.argv[6]) if len(sys.argv)>6 else 80,150,35
tiles=[];strips={}
for ln in open(trans):
    p=ln.split()
    if len(p)<3: continue
    tag,l=p[0],int(p[1])
    for i,q in enumerate(p[2:]):
        a,x=q.rsplit('@',1)
        if a!=cls: continue
        if (tag,l) not in strips: strips[(tag,l)]=cv2.imread('%s/%s_L%02d.png'%(S,tag,l))
        s=strips[(tag,l)]; x=int(x); x0=max(0,x-W//2)
        t=s[y0:y0+Hh,x0:x0+W].copy()
        if t.shape[1]<W: t=np.hstack([t,np.full((Hh,W-t.shape[1],3),255,np.uint8)])
        t=cv2.resize(t,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC)
        cv2.putText(t,'%s%d.%d'%(tag[1],l,i),(3,t.shape[0]-6),cv2.FONT_HERSHEY_SIMPLEX,0.6,(0,0,255),2)
        tiles.append(t)
per=10; th,tw=tiles[0].shape[:2]; rows=[]
for k in range(0,len(tiles),per):
    r=tiles[k:k+per]
    while len(r)<per: r.append(np.full((th,tw,3),255,np.uint8))
    rows.append(np.hstack(r))
img=np.vstack(rows)
for k in range(0,img.shape[0],th*4):
    cv2.imwrite(out.replace('.png','_%d.png'%(k//(th*4))),img[k:k+th*4])
print(len(tiles))
