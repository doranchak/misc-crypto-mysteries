"""Fit the 21x14 DotCode lattice to a medallion photo from rough anchors, then sample hole darkness.
usage: latfit.py image name ox oy ux uy vx vy [W H] [radius_frac] [--blobthresh T]
  (ox,oy) = image position of lattice cell (col0,row0); u = step to next column; v = step to next row."""
import os as _os
OUT = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'out')
import sys, cv2, numpy as np, json, argparse
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from dotcode_decode import decode_grid
ap = argparse.ArgumentParser()
ap.add_argument('image'); ap.add_argument('name')
ap.add_argument('o', type=float, nargs=2); ap.add_argument('u', type=float, nargs=2); ap.add_argument('v', type=float, nargs=2)
ap.add_argument('--W', type=int, default=21); ap.add_argument('--H', type=int, default=14)
ap.add_argument('--blob', type=int, default=0, help='dark threshold for blob refinement (0=off)')
ap.add_argument('--r', type=float, default=0.28)
ap.add_argument('--k', type=float, default=None, help='manual darkness threshold')
ap.add_argument('--force', default='', help='comma list r:c=0/1 overrides')
ap.add_argument('--out', default=OUT+'')
a = ap.parse_args()
img = cv2.imread(a.image); g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(float)
O = np.array(a.o); U = np.array(a.u); V = np.array(a.v)
W, H = a.W, a.H
def pos(c, r): return O + c * U + r * V
if a.blob:
    bw = (cv2.GaussianBlur(g, (5, 5), 0) < a.blob).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(bw)
    step = np.hypot(*U)
    pts = [cen[i] for i in range(1, n) if 0.15 * step**2 < st[i, 4] < 0.9 * step**2]
    pts = np.array(pts)
    for it in range(6):
        A = []; B = []
        M = np.array([U, V]).T; Minv = np.linalg.inv(M)
        for p in pts:
            cr = Minv @ (p - O); c, r = np.round(cr).astype(int)
            if 0 <= c < W and 0 <= r < H and (c + r) % 2 == 0 and np.hypot(*(p - pos(c, r))) < 0.35 * step:
                A.append([1, 0, c, 0, r, 0]); B.append(p[0]); A.append([0, 1, 0, c, 0, r]); B.append(p[1])
        sol, *_ = np.linalg.lstsq(np.array(A, float), np.array(B, float), rcond=None)
        O = sol[0:2]; U = sol[2:4]; V = sol[4:6]
    print('refined from', len(A) // 2, 'blobs: O', O.round(1), 'U', U.round(2), 'V', V.round(2))
step = min(np.hypot(*U), np.hypot(*V)); rad = max(2, int(a.r * step))
yy, xx = np.mgrid[-rad:rad + 1, -rad:rad + 1]; disk = (xx**2 + yy**2) <= rad**2
vals = np.zeros((H, W)); 
for r in range(H):
    for c in range(W):
        x, y = pos(c, r)
        xi, yi = int(round(x)), int(round(y))
        patch = g[yi - rad:yi + rad + 1, xi - rad:xi + rad + 1]
        vals[r, c] = patch[disk].mean() if patch.shape == disk.shape else 255
dots = np.array([vals[r, c] for r in range(H) for c in range(W) if (c + r) % 2 == 0])
offs = np.array([vals[r, c] for r in range(H) for c in range(W) if (c + r) % 2 == 1])
# threshold: Otsu-like on dot-position values
if a.k is None:
    s = np.sort(dots); best = None
    for t in s[5:-5]:
        lo = dots[dots <= t]; hi = dots[dots > t]
        sc = len(lo) * len(hi) * (lo.mean() - hi.mean())**2
        if best is None or sc > best[0]: best = (sc, t)
    k = best[1]
else: k = a.k
grid = [[1 if (c + r) % 2 == 0 and vals[r, c] <= k else 0 for c in range(W)] for r in range(H)]
for f in filter(None, a.force.split(',')):
    rc, v = f.split('='); rr, cc = map(int, rc.split(':')); grid[rr][cc] = int(v)
print('threshold', round(k, 1), 'holes', sum(map(sum, grid)), 'off-lattice darkest', round(offs.min(), 1))
marg = sorted([(abs(vals[r, c] - k), r, c, round(vals[r, c], 1)) for r in range(H) for c in range(W) if (c + r) % 2 == 0])[:8]
print('closest to threshold (|d|, row, col, value):', marg)
for r in range(H): print(''.join('#' if grid[r][c] else ('.' if (c + r) % 2 == 0 else ' ') for c in range(W)))
res = decode_grid(grid)
print('DECODE:', repr(res['text']), res['status'], 'mask', res['mask'], 'bad', res['bad_patterns'], 'data', res['data'])
ov = img.copy()
for r in range(H):
    for c in range(W):
        x, y = pos(c, r)
        if (c + r) % 2: cv2.circle(ov, (int(x), int(y)), 2, (255, 255, 0), -1)
        else: cv2.circle(ov, (int(x), int(y)), rad, (0, 0, 255) if grid[r][c] else (0, 255, 0), 2)
x0, y0 = (np.minimum.reduce([pos(0, 0), pos(W - 1, 0), pos(0, H - 1), pos(W - 1, H - 1)]) - 2 * step).astype(int)
x1, y1 = (np.maximum.reduce([pos(0, 0), pos(W - 1, 0), pos(0, H - 1), pos(W - 1, H - 1)]) + 2 * step).astype(int)
cv2.imwrite(f'{a.out}/ov_{a.name}.jpg', ov[max(0, y0):y1, max(0, x0):x1])
json.dump(dict(grid=grid, O=list(O), U=list(U), V=list(V), vals=vals.round(1).tolist(), threshold=float(k), decode=res['text'], status=res['status']), open(f'{a.out}/grid_{a.name}.json', 'w'))
