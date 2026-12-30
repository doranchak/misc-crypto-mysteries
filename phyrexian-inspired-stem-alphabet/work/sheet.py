import cv2, numpy as np, sys
tag=sys.argv[1]; L=[int(x) for x in sys.argv[2].split(',')]; half=int(sys.argv[3]); out=sys.argv[4]
rows=[]
for l in L:
    s=cv2.imread('%s_L%02d.png'%(tag,l))
    w=s.shape[1]
    seg=s[:, :w//2+60] if half==0 else s[:, w//2-60:]
    # tick marks every 100px
    seg=seg.copy()
    for x in range(0,seg.shape[1],100):
        cv2.line(seg,(x,0),(x,10),(0,0,255),2)
    cv2.putText(seg,'L%d%s'%(l,'a' if half==0 else 'b'),(5,30),cv2.FONT_HERSHEY_SIMPLEX,0.9,(0,0,255),2)
    rows.append(seg)
cv2.imwrite(out,np.vstack(rows))
