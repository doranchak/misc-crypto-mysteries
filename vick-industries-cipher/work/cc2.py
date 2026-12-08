import numpy as np, pickle, collections, time
from PIL import Image
from scipy import ndimage as ndi
t=time.time()
ccs=[]
for p in range(1,15):
    im=np.array(Image.open(f'source/P{p:02d}.jpg').convert('L'))
    b=im<128
    b[int(b.shape[0]*0.955):]=False
    lab,n=ndi.label(b,structure=np.ones((3,3)))
    objs=ndi.find_objects(lab)
    for i,sl in enumerate(objs):
        m=(lab[sl]==i+1)
        a=int(m.sum())
        if a<40: continue
        ccs.append(dict(page=p,y0=sl[0].start,y1=sl[0].stop,x0=sl[1].start,x1=sl[1].stop,area=a,bm=np.packbits(m,axis=None),shape=m.shape))
print(len(ccs),time.time()-t)
pickle.dump(ccs,open('work/ccs.pkl','wb'))
c=collections.Counter((d['shape'][0]//10*10,d['shape'][1]//10*10) for d in ccs)
print(c.most_common(30))
