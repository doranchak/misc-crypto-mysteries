import cv2, numpy as np, sys
tag=sys.argv[1]; l=int(sys.argv[2]); sc=float(sys.argv[3]) if len(sys.argv)>3 else 1.5
s=cv2.imread('%s_L%02d.png'%(tag,l))
s=s[30:190]
W=s.shape[1]; seg=660
rows=[]
for x0 in range(0,W,600):
    x1=min(W,x0+seg)
    p=s[:,x0:x1].copy()
    p=cv2.resize(p,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC)
    if p.shape[1]<int(seg*sc): p=np.hstack([p,np.full((p.shape[0],int(seg*sc)-p.shape[1],3),255,np.uint8)])
    for x in range(0,x1-x0,50):
        X=int(x*sc); cv2.line(p,(X,0),(X,8 if (x0+x)%100 else 18),(0,0,255),2)
        if (x0+x)%100==0: cv2.putText(p,str(x0+x),(X+3,16),cv2.FONT_HERSHEY_SIMPLEX,0.5,(0,0,255),1)
    rows.append(p)
    if x1>=W or x0+600>=W: break
cv2.imwrite('v_%s_%02d.png'%(tag,l),np.vstack(rows))
