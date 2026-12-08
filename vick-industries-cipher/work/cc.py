import numpy as np, json, collections
from PIL import Image
from scipy import ndimage as ndi
res={}
for R in [6,10,14,18,22]:
    allg=[]
    for p in range(1,15):
        im=np.array(Image.open(f'source/P{p:02d}.jpg').convert('L'))
        b=im<128
        b[int(b.shape[0]*0.955):]=False
        lab,n=ndi.label(b)
        sizes=ndi.sum(b,lab,range(1,n+1))
        keep=np.isin(lab,1+np.where(sizes>=40)[0])
        b=b&keep
        st=np.ones((2*R+1,2*R+1),bool)
        y,x=np.ogrid[-R:R+1,-R:R+1]; st=(x*x+y*y)<=R*R
        d=ndi.binary_dilation(b,st)
        l2,n2=ndi.label(d)
        objs=ndi.find_objects(l2)
        for i,sl in enumerate(objs):
            h=sl[0].stop-sl[0].start; w=sl[1].stop-sl[1].start
            allg.append((h-2*R,w-2*R))
    ws=[w for h,w in allg]
    print(R,len(allg),'width>200:',sum(w>200 for w in ws),'height>300:',sum(h>300 for h,w in allg))
