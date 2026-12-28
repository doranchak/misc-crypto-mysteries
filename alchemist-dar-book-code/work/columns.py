# Column-projection segmentation of the three symbol lines (non-white ink), prints x-ranges per symbol.
import sys
import numpy as np
from PIL import Image
im = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(int)
ink = (im.min(axis=2) < 205) & ((im[...,0] - im[...,1]) > 25)
bands = [('line1', 176, 207), ('line2', 210, 240), ('line3', 241, 270)]
for name, ya, yb in bands:
    col = ink[ya:yb].sum(axis=0)
    xs = np.where(col > 0)[0]
    segs = []
    start = prev = None
    for x in xs:
        if start is None: start = prev = x; continue
        if x - prev > 1:
            segs.append((start, prev)); start = x
        prev = x
    if start is not None: segs.append((start, prev))
    out = []
    for a, b in segs:
        rows = np.where(ink[ya:yb, a:b+1].any(axis=1))[0]
        out.append('%d-%d/%d-%d' % (a, b, ya+rows.min(), ya+rows.max()))
    print(name, len(segs)); print('  ' + ' '.join(out))
