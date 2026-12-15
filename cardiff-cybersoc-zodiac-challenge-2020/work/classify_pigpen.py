# Cluster the segmented Challenge-1 glyphs into shape classes (dot removed) + dot flag.
import sys, json
import numpy as np
from PIL import Image
from scipy import ndimage
src, boxes, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
im = np.array(Image.open(src).convert('L')).astype(int)
gl = json.load(open(boxes))
classes = []  # list of (bitmap) representatives
out = []
for g in gl:
    sub = im[g['y0']-1:g['y1']+1, g['x0']-1:g['x1']+1] < 128
    lab, n = ndimage.label(sub, structure=np.ones((3,3)))
    sizes = ndimage.sum(sub, lab, range(1, n+1))
    dot = False
    shape = sub.copy()
    for k, s in enumerate(sizes, 1):
        if s <= 12:
            dot = True; shape[lab == k] = False
    ys, xs = np.nonzero(shape)
    bm = shape[ys.min():ys.max()+1, xs.min():xs.max()+1]
    cid = None
    for i, c in enumerate(classes):
        if c.shape == bm.shape and (c ^ bm).sum() <= 3:
            cid = i; break
    if cid is None:
        classes.append(bm); cid = len(classes)-1
    g2 = dict(g); g2['cls'] = cid; g2['dot'] = dot; g2['dotsizes'] = [int(s) for s in sizes]
    out.append(g2)
print('n glyphs', len(out), 'n classes', len(classes))
for i, c in enumerate(classes):
    print('class', i, c.shape, 'count', sum(1 for g in out if g['cls']==i))
    for row in c:
        print('   ', ''.join('#' if v else '.' for v in row))
json.dump(out, open(outdir + '/glyphs_classified.json', 'w'))
