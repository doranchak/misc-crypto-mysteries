import cv2,numpy as np
def crop(src,cx,cy,L,out,r,f,ray,bits):
    a=cv2.imread(src); x0,y0=int(cx-r),int(cy-r); c=a[y0:y0+2*r,x0:x0+2*r].copy()
    c=cv2.resize(c,None,fx=f,fy=f,interpolation=cv2.INTER_CUBIC); m=c.copy()
    u=np.array([0,L]); v=np.array([L*np.sqrt(3)/2,-L/2]); dirs=[-u,v,v+u,u,-v,-v-u]
    p=np.array([cx-x0,cy-y0])*f
    for k,d in enumerate(dirs):
        q=p+d*f; col=(0,0,230) if k==ray else (0,150,0)
        if bits[k]=="0": continue
        cv2.line(m,tuple(int(t) for t in p),tuple(int(t) for t in q),col,2,cv2.LINE_AA)
    sep=np.full((c.shape[0],8,3),255,np.uint8)
    cv2.imwrite(out,np.hstack([c,sep,m]))
crop('src/reddit/hr.png',449,483,55.07,'img/faint_e_ray.png',64,3,4,'011110')
crop('src/imgur/A4PnF6z.png',740,360,82.27,'img/faint_N_ray.png',95,2,3,'001101')
