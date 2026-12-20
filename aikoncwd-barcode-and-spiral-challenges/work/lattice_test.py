import json, math, sys
import numpy as np
toks = json.load(open(sys.argv[1]))
W, H = 950, 587
phi = (1 + 5 ** .5) / 2
c = np.array([[t["cx"], t["cy"]] for t in toks])
for axis, L, oL in ((1, H, W), (0, W, H)):
    o = np.argsort(c[:, axis])
    other = c[o, 1 - axis] / oL
    d = np.diff(other) % 1
    print("sort by", "y" if axis else "x", "consecutive other-coordinate diffs (fraction):")
    print("  ", [round(x, 2) for x in d[:40]])
    print("   count near 0.382/0.618 (+-0.05):", int(((abs(d - 0.382) < .05) | (abs(d - 0.618) < .05)).sum()), "of", len(d), "expected random", round(len(d) * 0.2))
# nearest-neighbour distance stats (poisson vs blue noise)
from scipy.spatial import cKDTree
tr = cKDTree(c); dd, ii = tr.query(c, 2)
print("NN dist percentiles", np.percentile(dd[:, 1], [0, 5, 25, 50, 75, 95, 100]).round(1))
