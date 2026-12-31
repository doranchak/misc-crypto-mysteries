"""Detect drilled holes in a medallion photo and snap them to the 21x14 DotCode lattice.
usage: holes.py image x0 y0 x1 y1 [rot_deg] [thresh] [minarea] [maxarea] -> prints grid, writes overlay"""
import os as _os
OUT = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'out')
import sys, cv2, numpy as np, json
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from dotcode_decode import decode_grid

def detect(img, thresh, amin, amax, circ=0.55):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    g = cv2.GaussianBlur(g, (5, 5), 0)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)); g2 = clahe.apply(g)
    _, bw = cv2.threshold(g2, thresh, 255, cv2.THRESH_BINARY_INV)
    n, lab, st, cen = cv2.connectedComponentsWithStats(bw)
    pts = []
    for i in range(1, n):
        a = st[i, cv2.CC_STAT_AREA]; w = st[i, cv2.CC_STAT_WIDTH]; h = st[i, cv2.CC_STAT_HEIGHT]
        if amin <= a <= amax and 0.6 < w / max(h, 1) < 1.6 and a / (w * h) > circ:
            pts.append(cen[i])
    return np.array(pts), bw

def fit_lattice(pts, W=21, H=14):
    # estimate spacing & angle from nearest neighbours (diagonal neighbours in checkerboard lattice)
    from scipy.spatial import cKDTree
    t = cKDTree(pts); d, idx = t.query(pts, k=5)
    vecs = []
    for i in range(len(pts)):
        for j in idx[i, 1:]:
            v = pts[j] - pts[i]; vecs.append(v)
    vecs = np.array(vecs); L = np.hypot(vecs[:, 0], vecs[:, 1])
    dmin = np.median(d[:, 1])
    sel = vecs[(L > 0.7 * dmin) & (L < 1.3 * dmin)]
    ang = np.degrees(np.arctan2(sel[:, 1], sel[:, 0])) % 90  # diagonals ~45 deg
    a = np.median(ang) - 45.0
    step = dmin / np.sqrt(2)   # lattice step (column/row pitch)
    th = np.radians(a)
    R = np.array([[np.cos(th), np.sin(th)], [-np.sin(th), np.cos(th)]])
    q = pts @ R.T / step
    # best offset: snap to integer grid with parity constraint
    best = None
    for ox in np.linspace(0, 1, 20, endpoint=False):
        for oy in np.linspace(0, 1, 20, endpoint=False):
            r = q - [ox, oy]; e = np.abs(r - np.round(r)).sum()
            if best is None or e < best[0]: best = (e, ox, oy)
    _, ox, oy = best
    ij = np.round(q - [ox, oy]).astype(int)
    return ij, a, step, (ox, oy), R

def to_grid(ij, W=21, H=14):
    cx = ij[:, 0] - ij[:, 0].min(); cy = ij[:, 1] - ij[:, 1].min()
    w = cx.max() + 1; h = cy.max() + 1
    return cx, cy, w, h

if __name__ == '__main__':
    f = sys.argv[1]; x0, y0, x1, y1 = map(int, sys.argv[2:6])
    thresh = int(sys.argv[6]) if len(sys.argv) > 6 else 60
    amin = int(sys.argv[7]) if len(sys.argv) > 7 else 50
    amax = int(sys.argv[8]) if len(sys.argv) > 8 else 2000
    img = cv2.imread(f)[y0:y1, x0:x1]
    pts, bw = detect(img, thresh, amin, amax)
    ij, a, step, off, R = fit_lattice(pts)
    cx, cy, w, h = to_grid(ij)
    print('holes', len(pts), 'angle', round(a, 2), 'step', round(step, 1), 'extent', w, 'x', h)
    grid = [[0] * w for _ in range(h)]
    for x, y in zip(cx, cy): grid[y][x] = 1
    par = set((x + y) % 2 for x, y in zip(cx, cy))
    print('parities', par)
    for r in grid: print(''.join('#' if v else '.' for v in r))
    ov = img.copy()
    for p in pts: cv2.circle(ov, (int(p[0]), int(p[1])), int(step * 0.35), (0, 0, 255), 2)
    cv2.imwrite(sys.argv[9] if len(sys.argv) > 9 else OUT+'/overlay.jpg', ov)
    json.dump(grid, open(OUT+'/lastgrid.json', 'w'))
