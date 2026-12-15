"""Find row/column centres of the red-ink glyph grid by projection profiles."""
import sys
import numpy as np
from PIL import Image
im = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(int)
r, g, b = im[..., 0], im[..., 1], im[..., 2]
red = (r - g > 60) & (r > 120)           # red/magenta ink
blue = (b - r > 30) & (b - g > 10)       # blue ballpoint annotations
print('red px', red.sum(), 'blue px', blue.sum())
rows = red.sum(1)
def runs(p, thr, minlen):
    out = []; on = False
    for i, v in enumerate(p):
        if v > thr and not on: s = i; on = True
        elif v <= thr and on:
            if i - s >= minlen: out.append((s, i))
            on = False
    return out
rr = runs(np.convolve(rows, np.ones(9)/9, 'same'), 30, 15)
print(len(rr), 'row bands:', [(a, b) for a, b in rr])
np.save(sys.argv[2], red)
