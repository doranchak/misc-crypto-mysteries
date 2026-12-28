# Find red-ink connected components in the clue image (symbol region) and print boxes per text line.
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
im = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(int)
r,g,b = im[...,0], im[...,1], im[...,2]
red = (r - (g+b)/2 > 40)
red[:170] = False   # ignore the black quote text above
lab, n = ndimage.label(red, structure=np.ones((3,3)))
objs = ndimage.find_objects(lab)
boxes = []
for i, sl in enumerate(objs):
    y0, y1 = sl[0].start, sl[0].stop; x0, x1 = sl[1].start, sl[1].stop
    area = int((lab[sl] == i+1).sum())
    if area < 4: continue
    boxes.append((x0, y0, x1, y1, area))
# group into 3 text lines by y center
for name, (ya, yb) in [('line1', (170, 208)), ('line2', (208, 240)), ('line3', (240, 275))]:
    row = sorted([bx for bx in boxes if ya <= (bx[1]+bx[3])/2 < yb])
    print(name, len(row))
    print('  ' + ' '.join('%d-%d/%d-%d(%d)' % (x0, x1, y0, y1, a) for x0, y0, x1, y1, a in row))
