import cv2, numpy as np, sys
tag=sys.argv[1]; l=int(sys.argv[2]); x0=int(sys.argv[3]); x1=int(sys.argv[4]); out=sys.argv[5]; sc=float(sys.argv[6]) if len(sys.argv)>6 else 2
s=cv2.imread('%s_L%02d.png'%(tag,l))[:, x0:x1].copy()
s=cv2.resize(s,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC)
for x in range(0,x1-x0,50):
    cv2.line(s,(int(x*sc),0),(int(x*sc),12 if x%100 else 25),(0,0,255),2)
    if x%100==0: cv2.putText(s,str(x0+x),(int(x*sc)+3,22),cv2.FONT_HERSHEY_SIMPLEX,0.6,(0,0,255),2)
cv2.imwrite(out,s)
