"""Find text-line bands on the p.24 cipher crop by horizontal ink projection."""
import sys
import numpy as np
from PIL import Image

src = sys.argv[1]
im = np.asarray(Image.open(src).convert('L'), dtype=float)
# ink = dark pixels; restrict to columns 150..1950 to avoid margin notes
ink = (im[:, 150:1950] < 95).sum(axis=1)
k = 15
sm = np.convolve(ink, np.ones(k) / k, mode='same')
thr = 0.35 * sm.max()
bands, inb, start = [], False, 0
for y, v in enumerate(sm):
    if v > thr and not inb:
        inb, start = True, y
    elif v <= thr and inb:
        inb = False
        if y - start > 15:
            bands.append((start, y))
if inb:
    bands.append((start, len(sm)))
for i, (a, b) in enumerate(bands):
    print(i + 1, a, b, (a + b) // 2, b - a)
