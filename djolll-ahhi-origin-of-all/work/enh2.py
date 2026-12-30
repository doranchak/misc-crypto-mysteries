import cv2, numpy as np, sys
# enh2.py in out x0 y0 x1 y1 scale  -- bg subtract + unsharp
img=cv2.imread(sys.argv[1],0)
x0,y0,x1,y1=map(int,sys.argv[3:7]); s=float(sys.argv[7])
c=img[y0:y1,x0:x1].astype(np.float32)
bg=cv2.GaussianBlur(c,(0,0),25)
d=bg-c
bl=cv2.GaussianBlur(d,(0,0),2.5)
d=d+1.2*(d-bl)
d=np.clip(255-d*3.2,0,255).astype(np.uint8)
d=cv2.resize(d,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
cv2.imwrite(sys.argv[2],d)
