import numpy as np, cv2
def load(path):
    im=cv2.imread(path).astype(np.float32)
    return im[...,2].copy()   # red channel, full image coords
def kernel(theta_deg, L=17, off=5, size=31):
    k=np.zeros((size,size),np.float32); c=size//2
    t=np.deg2rad(theta_deg); d=np.array([np.cos(t),-np.sin(t)]); n=np.array([np.sin(t),np.cos(t)])
    n_s=0
    for s in np.linspace(-L/2,L/2,L*2):
        for w,o in ((1.0,0),(-0.5,off),(-0.5,-off)):
            p=c+s*d+o*n
            x,y=p
            x0,y0=int(np.floor(x)),int(np.floor(y)); fx,fy=x-x0,y-y0
            for dx,dy,ww in ((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)):
                k[y0+dy,x0+dx]+=w*ww
    k/= (L*2)
    return k
def ridges(I):
    return {th: cv2.filter2D(I,-1,kernel(th)) for th in (90,30,150)}
