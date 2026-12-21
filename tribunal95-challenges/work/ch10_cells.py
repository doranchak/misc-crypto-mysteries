import sys, numpy as np
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB'); out = sys.argv[2]
a = np.array(im).astype(int)
# ink = saturated pixels (colored marker)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
sat = (np.max(a, 2) - np.min(a, 2)) > 60
colsum = sat.sum(0); rowsum = sat.sum(1)
def bounds(s, n, minlen):
    # split into n bands by finding low-ink gaps
    idx = np.where(s > s.max()*0.02)[0]
    return idx
H, W = sat.shape
# simple: find column gaps
def segments(proj, thr):
    on = proj > thr
    segs = []; start = None
    for i, v in enumerate(on):
        if v and start is None: start = i
        if not v and start is not None:
            segs.append((start, i)); start = None
    if start is not None: segs.append((start, len(on)))
    return segs
cs = segments(colsum, 3); rs = segments(rowsum, 3)
print('col segs', len(cs), cs)
print('row segs', len(rs), rs)
