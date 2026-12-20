# For QR versions 1-3, scan axis-aligned grid geometry (x0,sx,y0,sy) and score how well
# bilinear samples at module centres agree with the known function patterns
# (finders+separators, timing, alignment, dark module).  Usage: qr_version_scan.py img qrlib_dir
import sys
sys.path.insert(0, sys.argv[2])
from PIL import Image
import numpy as np
from scipy.ndimage import map_coordinates
from qrlib import function_map

a = np.array(Image.open(sys.argv[1]))[..., 0].astype(float)
for ver in (1, 2, 3):
    n = 17 + 4 * ver
    known, val, f1, f2 = function_map(ver)
    ki, kj = np.nonzero(known)
    kv = val[known].astype(float)
    kv = (kv - kv.mean()) / kv.std()
    # timing-only subset (most discriminative between versions)
    tm = np.array([(i == 6 and 8 <= j < n - 8) or (j == 6 and 8 <= i < n - 8) for i, j in zip(ki, kj)])
    best = []
    for W in np.arange(50, 60.01, 0.25):
        sx = W / n
        for x0 in np.arange(447.5, 454.01, 0.25):
            X = x0 + (kj + 0.5) * sx
            for H in np.arange(53, 63.01, 0.25):
                sy = H / n
                for y0 in np.arange(180.5, 188.01, 0.25):
                    Y = y0 + (ki + 0.5) * sy
                    v = map_coordinates(a, [Y - 0.5, X - 0.5], order=1)
                    v = -(v - v.mean()) / (v.std() + 1e-9)
                    sc = (v * kv).mean()
                    best.append((sc, (v[tm] * kv[tm]).mean(), x0, W, y0, H))
    best.sort(reverse=True)
    print('version', ver, 'n', n)
    for b in best[:5]:
        print('  corr %.3f timing-corr %.3f x0 %.2f W %.2f (sx %.3f) y0 %.2f H %.2f (sy %.3f)' % (b[0], b[1], b[2], b[3], b[3] / n, b[4], b[5], b[5] / n))
