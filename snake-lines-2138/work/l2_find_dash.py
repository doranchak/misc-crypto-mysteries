# Search layer2 payload variants for UTF-8 em dash / middle dot (format seen in the zip payload)
import sys, numpy as np, itertools
from PIL import Image
B = np.array(Image.open(sys.argv[1])).astype(int)
T = 202
H, W, _ = B.shape
mask = B.min(2) >= T
for mode in ('raster', 'bous_abs', 'bous_odd', 'raster_rl'):
    pts = []
    for y in range(69, 112):
        xs = np.nonzero(mask[y])[0]
        if mode == 'bous_abs' and y % 2 == 1: xs = xs[::-1]
        if mode == 'bous_odd' and y % 2 == 0: xs = xs[::-1]
        if mode == 'raster_rl': xs = xs[::-1]
        pts.extend((y, x) for x in xs)
    ys = np.array([p[0] for p in pts]); xs = np.array([p[1] for p in pts])
    V = B[ys, xs] & 1
    for perm in itertools.permutations(range(3)):
        for inv in (0, 1):
            bits0 = V[:, perm].reshape(-1)[:4712] ^ inv
            for off in range(8):
                for msb in (True, False):
                    b = bits0[off:]; n = len(b) // 8 * 8
                    w = (1 << np.arange(7, -1, -1)) if msb else (1 << np.arange(8))
                    by = (b[:n].reshape(-1, 8) * w).sum(1).astype(np.uint8).tobytes()
                    c = by.count(b'\xe2\x80\x94') + by.count(b'\xc2\xb7')
                    if c >= 3: print(mode, ''.join('RGB'[p] for p in perm), inv, off, msb, c)
print('done')
