# Payload variants: orderings x channel perms x bit order x bit offset x inversion; score by UTF-8 validity / printable ASCII / Cyrillic lead bytes
import sys, numpy as np, itertools
from PIL import Image
B = np.array(Image.open(sys.argv[1])).astype(int)
H, W, _ = B.shape
mask = B.min(2) >= int(sys.argv[2]) if len(sys.argv) > 2 else B.min(2) >= 200
rows = [np.nonzero(mask[y])[0] for y in range(H)]
def utf8_score(by):
    s = by.decode('utf-8', errors='replace')
    bad = s.count('�')
    return 1 - bad / max(1, len(s)), s
res = []
for mode in ('raster', 'bous_abs', 'bous_odd', 'raster_rl'):
    pts = []
    for y in range(69, 112):
        xs = rows[y]
        if mode == 'bous_abs' and y % 2 == 1: xs = xs[::-1]
        if mode == 'bous_odd' and y % 2 == 0: xs = xs[::-1]
        if mode == 'raster_rl': xs = xs[::-1]
        pts.extend((y, x) for x in xs)
    ys = np.array([p[0] for p in pts]); xs = np.array([p[1] for p in pts])
    V = B[ys, xs] & 1
    for perm in itertools.permutations(range(3)):
        bits0 = V[:, perm].reshape(-1)[:4766]
        for inv in (0, 1):
            for off in range(8):
                bits = bits0[off:] ^ inv
                for msb in (True, False):
                    n = len(bits) // 8 * 8
                    w = (1 << np.arange(7, -1, -1)) if msb else (1 << np.arange(8))
                    by = (bits[:n].reshape(-1, 8) * w).sum(1).astype(np.uint8)
                    cyr = np.isin(by, [0xD0, 0xD1]).mean()
                    pr = ((by >= 32) & (by < 127)).mean()
                    u, _ = utf8_score(by.tobytes())
                    res.append((round(u, 3), round(pr, 3), round(cyr, 3), mode, ''.join('RGB'[p] for p in perm), inv, off, msb))
for key in (0, 1, 2):
    res.sort(key=lambda r: -r[key])
    print('top by', ['utf8', 'printable', 'cyr'][key])
    for r in res[:4]: print('  ', r)
