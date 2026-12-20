# Repeating-key XOR break of the layer2 payload under extraction variants; print scores + keys only
import sys, numpy as np, itertools
from PIL import Image
B = np.array(Image.open(sys.argv[1])).astype(int)
T = 202; NB = 4712
H, W, _ = B.shape
mask = B.min(2) >= T
# English-ish byte score: letters, space, common punctuation (also allow UTF-8 Cyrillic lead/cont bytes moderately)
sc = np.full(256, -3.0)
for c in b'etaoinshrdlucmfwypvbgkjqxz': sc[c] = 2.0; sc[c - 32] = 1.0
sc[ord(' ')] = 2.5
for c in b'.,\'"!?-:;0123456789\n': sc[c] = 0.5
for c in range(0xD0, 0xD2): sc[c] = 1.5
for c in range(0x80, 0xC0): sc[c] = 0.3
res = []
for mode in ('bous_abs', 'raster'):
    pts = []
    for y in range(69, 112):
        xs = np.nonzero(mask[y])[0]
        if mode == 'bous_abs' and y % 2 == 1: xs = xs[::-1]
        pts.extend((y, x) for x in xs)
    ys = np.array([p[0] for p in pts]); xs = np.array([p[1] for p in pts])
    V = B[ys, xs] & 1
    for perm in itertools.permutations(range(3)):
        bits0 = V[:, perm].reshape(-1)[:NB]
        for off in range(8):
            for msb in (True, False):
                b = bits0[off:]; n = len(b) // 8 * 8
                w = (1 << np.arange(7, -1, -1)) if msb else (1 << np.arange(8))
                by = (b[:n].reshape(-1, 8) * w).sum(1).astype(np.uint8)
                for k in range(1, 33):
                    key = []; tot = 0
                    for j in range(k):
                        col = by[j::k]
                        best = max(range(256), key=lambda kb: sc[col ^ kb].sum())
                        key.append(best); tot += sc[col ^ best].sum()
                    res.append((tot / len(by), mode, ''.join('RGB'[p] for p in perm), off, msb, k, bytes(key)))
res.sort(key=lambda r: -r[0])
for r in res[:12]: print(round(r[0], 3), r[1:6], r[6].hex())
