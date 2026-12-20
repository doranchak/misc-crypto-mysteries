import sys, cv2, numpy as np
src,out=sys.argv[1],sys.argv[2]
x0,y0,x1,y1=map(int,sys.argv[3:7]); sc=float(sys.argv[7]); sig=float(sys.argv[8]); flip=sys.argv[9] if len(sys.argv)>9 else ''
im=cv2.imread(src)
g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32)
bg=cv2.GaussianBlur(g,(0,0),40)
d=g-bg
d=cv2.GaussianBlur(d,(0,0),sig)
d=d[y0:y1,x0:x1]
lo,hi=np.percentile(d,0.5),np.percentile(d,99.5)
d=np.clip((d-lo)/(hi-lo)*255,0,255).astype(np.uint8)
if 'h' in flip: d=d[:,::-1]
if 'v' in flip: d=d[::-1,:]
d=cv2.resize(d,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC)
cv2.imwrite(out,d)
