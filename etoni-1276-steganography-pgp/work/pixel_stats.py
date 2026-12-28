import sys, numpy as np
from PIL import Image
from collections import Counter
im = Image.open(sys.argv[1]); a = np.array(im)
print(im.mode, a.shape, a.dtype)
for c,n in enumerate('RGB'):
    ch = a[:,:,c]
    print(n, 'unique', len(np.unique(ch)), 'min', ch.min(), 'max', ch.max(), 'mean', round(ch.mean(),2))
# colour histogram
flat = a.reshape(-1,3); cols = Counter(map(tuple, flat[::1]))
print('distinct colours', len(cols)); print('top', cols.most_common(12))
# LSB in pure black region and overall
for c,n in enumerate('RGB'):
    for b in range(3):
        bits = (a[:,:,c]>>b)&1
        print(n,'bit',b,'ones frac', round(bits.mean(),5))
# Is R==G==B ?
print('R==G', (a[:,:,0]==a[:,:,1]).mean(), 'G==B', (a[:,:,1]==a[:,:,2]).mean())
# first rows LSB
