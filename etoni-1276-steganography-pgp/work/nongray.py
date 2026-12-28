import sys, numpy as np
from PIL import Image
a = np.array(Image.open(sys.argv[1])).astype(int)
m = (a[:,:,0]!=a[:,:,1])|(a[:,:,1]!=a[:,:,2])
ys,xs = np.nonzero(m)
print('non-gray pixels', m.sum())
print('rows range', ys.min(), ys.max(), 'cols range', xs.min(), xs.max())
print('distinct rows', len(set(ys)), 'first rows', sorted(set(ys))[:10])
for y,x in list(zip(ys,xs))[:40]:
    print(y,x,a[y,x].tolist())
# differences from gray (use G as reference?)
d = a[m]
print('diff patterns R-G,B-G', np.unique(np.stack([d[:,0]-d[:,1], d[:,2]-d[:,1]],1), axis=0, return_counts=True))
