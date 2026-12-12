import sys, numpy as np
from PIL import Image
im = np.array(Image.open(sys.argv[1]).convert('RGB')).astype(int)
H, W, _ = im.shape
print(W, H)
# lavender-grey colour: sample
lav = im[10,10]
print('lav sample', lav)
mask = (np.abs(im - lav).sum(axis=2) <= 6)
# find column boundaries: transitions in mask along rows
colprof = mask.mean(axis=0)
rowprof = mask.mean(axis=1)
# detect transitions
def edges(m, axis):
    d = np.diff(m.astype(int), axis=axis)
    s = np.abs(d).sum(axis=1-axis)
    return [i+1 for i in np.nonzero(s)[0]]
ce = edges(mask, 1); re_ = edges(mask, 0)
print('col edges', ce)
print('row edges', re_)
cw = W/17; rh = H/7
grid = []
for r in range(7):
    row = []
    for c in range(17):
        y0,y1 = int(r*rh+8), int((r+1)*rh-8)
        x0,x1 = int(c*cw+8), int((c+1)*cw-8)
        f = mask[y0:y1, x0:x1].mean()
        row.append(1 if f>0.5 else 0)
        if 0.02 < f < 0.98: print('ambiguous', r, c, f)
    grid.append(row)
for row in grid: print(''.join('#' if v else '.' for v in row))
import json
json.dump(grid, open(sys.argv[2],'w'))
