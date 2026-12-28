"""Shared: read a star image into pairs (identical star art, ignoring 1-3 highlight pixels)."""
import numpy as np
from PIL import Image

BGCOL = (40, 35, 28)

def load(path):
    a = np.array(Image.open(path).convert('RGB')).astype(int)
    return a[::3, ::3]          # image is a 3x nearest-neighbour upscale of 17px cells

def star_cells(b, n):
    out = {}
    for r in range(n):
        for c in range(n):
            p = b[r*17:(r+1)*17, c*17:(c+1)*17].copy()
            m = (p == BGCOL).all(-1); p[m] = 0     # drop grey background star
            if p.any():
                out[(r, c)] = p
    return out

def pairs(path, n):
    """Return list of pairs [(r,c),(r,c)], ordered by reading order of first star."""
    cs = star_cells(load(path), n)
    keys = sorted(cs)
    d = {}
    for i, a in enumerate(keys):
        for b2 in keys[i+1:]:
            d[(a, b2)] = int((cs[a] != cs[b2]).any(-1).sum())
    used, prs = set(), []
    for (a, b2), v in sorted(d.items(), key=lambda kv: kv[1]):
        if a in used or b2 in used:
            continue
        if v > 45:
            break
        prs.append(tuple(sorted([a, b2]))); used |= {a, b2}
    left = [k for k in keys if k not in used]
    assert not left, ('unpaired', left)
    prs.sort()
    return prs, cs
