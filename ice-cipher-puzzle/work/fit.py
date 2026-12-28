import sys, numpy as np, cv2
sys.path.insert(0,'work')
from ridge import load, ridges
I=load(sys.argv[1]); R=ridges(I)
H,W=I.shape
def score(x0,h,y0):
    a=2*h/np.sqrt(3); tot=0; n=0
    vals=[]
    for k in range(-2,40):
        x=x0+k*h
        if x<30 or x>824: continue
        for m in range(-2,40):
            y=y0+m*a+(k%2)*a/2
            # vertical edge midpoint (x, y+a/2); diag edges to k+1
            for (mx,my,th) in ((x,y+a/2,90),(x+h/2,y+a/4*1,None),):
                pass
            pts=[(x,y+a/2,90),(x+h/2,y-a/4,30),(x+h/2,y+a/4,150)]
            for mx,my,th in pts:
                if 32<mx<822 and 32<my<822:
                    vals.append(R[th][int(round(my)),int(round(mx))])
    vals=np.array(vals)
    return np.mean(np.abs(vals)), vals
best=None
h=31.75
for x0 in np.arange(28,28+h,0.5):
    for y0 in np.arange(28,28+2*h/np.sqrt(3),0.5):
        s,_=score(x0,h,y0)
        if best is None or s>best[0]: best=(s,x0,y0)
print('coarse',best)
s0,x0,y0=best
for h in np.arange(31.5,32.0,0.05):
    for dx in np.arange(-1,1.01,0.25):
        for dy in np.arange(-1,1.01,0.25):
            s,_=score(x0+dx,h,y0+dy)
            if s>best[0]: best=(s,x0+dx,y0+dy,h)
print('fine',best)
