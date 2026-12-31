import cv2,numpy as np,sys
# unwrap.py img cx cy r0 r1 out [width] ; angle 0 = 12 o'clock, clockwise; row 0 = outer radius
im=cv2.imread(sys.argv[1]); cx,cy,r0,r1=map(float,sys.argv[2:6]); out=sys.argv[6]
W=int(sys.argv[7]) if len(sys.argv)>7 else int(2*np.pi*(r0+r1)/2)
H=int(r1-r0)
th=np.linspace(0,2*np.pi,W,endpoint=False)
rr=np.linspace(r1,r0,H)
T,Rr=np.meshgrid(th,rr)
mx=(cx+Rr*np.sin(T)).astype(np.float32); my=(cy-Rr*np.cos(T)).astype(np.float32)
u=cv2.remap(im,mx,my,cv2.INTER_CUBIC)
cv2.imwrite(out,u); print(u.shape)
