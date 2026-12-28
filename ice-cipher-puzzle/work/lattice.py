import sys, numpy as np, cv2
path=sys.argv[1]
im=cv2.imread(path).astype(np.float32)
I=im[...,2]  # red channel
I=I[28:826,28:826]
def ridge_profile(img):
    # vertical ridge: center minus sides
    L=np.roll(img,4,axis=1); R=np.roll(img,-4,axis=1)
    rv=img-0.5*(L+R)
    rv=cv2.blur(rv,(1,21))
    rv=np.clip(rv,0,None)
    return rv
H,W=I.shape
out={}
for ang in (0,60,-60):
    M=cv2.getRotationMatrix2D((W/2,H/2),ang,1.0)
    rot=cv2.warpAffine(I,M,(W,H),borderValue=float('nan'))
    rv=ridge_profile(np.nan_to_num(rot,nan=0))
    prof=rv[200:600,:].sum(0)
    out[ang]=prof
    # find peaks
    p=prof[100:700]
    idx=[i+100 for i in range(1,len(p)-1) if p[i]>p[i-1] and p[i]>=p[i+1] and p[i]>np.percentile(p,85)]
    print(ang, idx[:40])
    # periodicity via autocorrelation
    q=prof[150:650]-prof[150:650].mean()
    ac=np.correlate(q,q,'full')[len(q)-1:]
    best=sorted(range(10,200),key=lambda k:-ac[k])[:5]
    print('  ac best lags',best)
