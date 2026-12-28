"""crop.py x0 y0 x1 y1 scale out -- background-normalised, contrast-stretched crop of the whiteboard photo"""
import sys, cv2, numpy as np
x0,y0,x1,y1=map(int,sys.argv[1:5]); sc=float(sys.argv[5]); out=sys.argv[6]
g=cv2.imread('src/user-supplied/whiteboard_original.jpg',cv2.IMREAD_GRAYSCALE)
p=80
G=g[max(0,y0-p):y1+p, max(0,x0-p):x1+p].astype(np.float32)
bg=cv2.GaussianBlur(cv2.dilate(G,np.ones((15,15),np.uint8)),(0,0),12)
n=np.clip(G/np.maximum(bg,1),0,1)
n=cv2.GaussianBlur(n,(0,0),1.2)
lo,hi=np.percentile(n,1),np.percentile(n,60)
n=np.clip((n-lo)/(hi-lo+1e-6),0,1)
oy=y0-max(0,y0-p); ox=x0-max(0,x0-p)
n=n[oy:oy+(y1-y0), ox:ox+(x1-x0)]
im=(n*255).astype(np.uint8)
if sc!=1: im=cv2.resize(im,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_CUBIC)
cv2.imwrite(out,im)
