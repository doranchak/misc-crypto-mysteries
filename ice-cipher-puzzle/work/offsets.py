import sys, numpy as np, cv2
sys.path.insert(0,'work')
from ridge import load, ridges
I=load(sys.argv[1]); h=float(sys.argv[2]); R=ridges(I)
H,W=I.shape
yy,xx=np.mgrid[0:H,0:W]
inside=(xx>40)&(xx<814)&(yy>40)&(yy<814)
s3=np.sqrt(3)
res={}
for th,(nx,ny) in {90:(1,0),30:(0.5,s3/2),150:(-0.5,s3/2)}.items():
    c=xx*nx+yy*ny
    w=np.clip(R[th],0,None)*inside
    # circular mean of phase
    ph=2*np.pi*c/h
    z=(w*np.exp(1j*ph)).sum()
    off=(np.angle(z)/(2*np.pi)*h)%h
    res[th]=off
    print(th,'offset',round(off,2),'strength',round(abs(z)/w.sum(),3))
x0=res[90]; d=((res[30]-res[150]-x0)/h)%1
print('delta',round(d,3))
