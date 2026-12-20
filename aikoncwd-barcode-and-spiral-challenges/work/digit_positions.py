"""Find x-centres of the white digits in the two stage-2 images, to show the half-step interleave."""
import sys
import numpy as np
from PIL import Image
for f in sys.argv[1:]:
    a = np.array(Image.open(f).convert("RGB")).astype(int)
    white = (a.min(axis=2) > 200)[60:100]
    col = white.any(axis=0)
    xs, start = [], None
    for x, v in enumerate(list(col) + [False]):
        if v and start is None: start = x
        if not v and start is not None:
            xs.append((start + x - 1) / 2); start = None
    print(f, len(xs), "glyph centres:", [round(x) for x in xs])
