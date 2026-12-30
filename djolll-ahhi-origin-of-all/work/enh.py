import cv2, numpy as np, sys
# usage: enh.py in out x0 y0 x1 y1 [scale]
img=cv2.imread(sys.argv[1],0)
x0,y0,x1,y1=map(int,sys.argv[3:7]); s=float(sys.argv[7]) if len(sys.argv)>7 else 1.0
c=img[y0:y1,x0:x1].astype(np.float32)
bg=cv2.GaussianBlur(c,(0,0),30)
d=np.clip(255-(bg-c)*4.0,0,255).astype(np.uint8)
if s!=1.0: d=cv2.resize(d,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
cv2.imwrite(sys.argv[2],d)
