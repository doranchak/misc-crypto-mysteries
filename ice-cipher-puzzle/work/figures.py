import cv2,numpy as np,json
cols=[(40,40,200),(30,140,30),(190,90,20)]
def layers_fig(tag,out):
    tiles=[]
    for i in range(3):
        im=cv2.imread(f'results/layer_{tag}_{i}.png')
        im[np.all(im<100,axis=2)]=cols[i]
        im=cv2.resize(im[20:840,20:840],(400,400),interpolation=cv2.INTER_AREA)
        cv2.putText(im,f'layer {i}',(10,392),cv2.FONT_HERSHEY_SIMPLEX,0.6,(80,80,80),1,cv2.LINE_AA)
        tiles.append(im); tiles.append(np.full((400,10,3),255,np.uint8))
    cv2.imwrite(out,np.hstack(tiles[:-1]))
layers_fig('orig','img/layers_orig.png'); layers_fig('hint','img/layers_hint.png')
def crop(src,cx,cy,L,out,r=70,f=5,ray=None):
    a=cv2.imread(src); x0,y0=int(cx-r),int(cy-r); c=a[y0:y0+2*r,x0:x0+2*r].copy()
    c=cv2.resize(c,None,fx=f,fy=f,interpolation=cv2.INTER_CUBIC)
    u=np.array([0,L]); v=np.array([L*np.sqrt(3)/2,-L/2]); dirs=[-u,v,v+u,u,-v,-v-u]
    p=np.array([cx-x0,cy-y0])*f
    for k,d in enumerate(dirs):
        q=p+d*f
        col=(0,0,255) if k==ray else (0,170,0)
        for t in np.linspace(0.08,0.92,12):
            s=p+(q-p)*t; cv2.circle(c,(int(s[0]),int(s[1])),3 if k==ray else 2,col,-1)
    cv2.imwrite(out,c)
crop('src/reddit/hr.png',449,483,55.07,'img/faint_e_ray.png',r=64,f=4,ray=4)
crop('src/imgur/A4PnF6z.png',740,360,82.27,'img/faint_N_ray.png',r=95,f=3,ray=3)
