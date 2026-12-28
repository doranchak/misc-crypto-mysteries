"""Segment the red-ink glyph strip into columns; print x-ranges and save an enhanced strip."""
import sys
from PIL import Image
import numpy as np
im = Image.open(sys.argv[1]).convert('RGB')
a = np.asarray(im).astype(float)
y0, y1, x0, x1 = 1680, 1845, 240, 1660
sub = a[y0:y1, x0:x1]
redness = sub[:, :, 0] - (sub[:, :, 1] + sub[:, :, 2]) / 2
np.save(sys.argv[2] + '/redness.npy', redness)
m = redness > 25
col = m.sum(0)
# find runs of ink columns
runs = []
inrun = False
for x, v in enumerate(col):
    if v > 0 and not inrun:
        s = x; inrun = True
    elif v == 0 and inrun:
        runs.append((s + x0, x - 1 + x0)); inrun = False
print(len(runs))
print(runs)
# enhanced image
e = np.clip((redness - 5) * 6, 0, 255)
Image.fromarray((255 - e).astype(np.uint8)).resize(((x1 - x0) * 2, (y1 - y0) * 2), Image.LANCZOS).save(sys.argv[2] + '/strip_enh.png')
