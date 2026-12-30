import numpy as np
from PIL import Image
from scipy import ndimage
im=np.array(Image.open('/Users/doranchak/Downloads/reddit-codes/101/3zam96nvm9e61.jpg').convert('RGB')).astype(int)
f=1.4757
y0,y1,x0,x1=[int(v*f) for v in (540,650,480,1740)]
sub=im[y0:y1,x0:x1]
R,G,B=sub[...,0],sub[...,1],sub[...,2]
ink=((B-G)>35)&((B-R)>-10)&(G<170)
ink=ndimage.binary_closing(ink,iterations=2)
lab,n=ndimage.label(ink)
objs=ndimage.find_objects(lab)
out=[]
for i,sl in enumerate(objs):
    sz=(lab[sl]==i+1).sum()
    if sz<300: continue
    ys,xs=sl
    out.append((xs.start,xs.stop,ys.start,ys.stop,sz))
out.sort()
for o in out: print(o, 'cy=%.0f h=%d w=%d'%((o[2]+o[3])/2,o[3]-o[2],o[1]-o[0]))
Image.fromarray((~ink*255).astype('uint8')).save('s4ink.png')
