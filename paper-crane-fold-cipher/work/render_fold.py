"""Render the folded state (from crane_fold.py) textured with the puzzle image.
usage: python3.11 -I render_fold.py state.json puzzle.png out_prefix [paper_tf]
paper_tf: one of id, fx, fy, rot90, rot180, rot270, tr, atr (applied to CP coords
before looking up the puzzle image), default id.
The puzzle image square spans pixels 500..2500 in both axes.
"""
import sys, json, functools
import numpy as np, cv2
from matplotlib.path import Path

st = json.load(open(sys.argv[1]))
img = cv2.imread(sys.argv[2])
pref = sys.argv[3]
tfname = sys.argv[4] if len(sys.argv) > 4 else 'id'
INV = len(sys.argv) > 5 and sys.argv[5] == 'inv'  # drawing is on the other paper side
TF = {
    'id': lambda x, y: (x, y), 'fx': lambda x, y: (1 - x, y), 'fy': lambda x, y: (x, 1 - y),
    'rot90': lambda x, y: (1 - y, x), 'rot180': lambda x, y: (1 - x, 1 - y), 'rot270': lambda x, y: (y, 1 - x),
    'tr': lambda x, y: (y, x), 'atr': lambda x, y: (1 - y, 1 - x)}[tfname]
verts = st['verts']; faces = st['faces']; T = [np.array(t) for t in st['T']]; flip = st['flip']
order = {tuple(map(int, k.split(','))): v for k, v in st['order'].items()}
F = len(faces)
fpoly = [np.array([(T[fi] @ np.array([*verts[v], 1]))[:2] for v in f]) for fi, f in enumerate(faces)]
paths = [Path(p) for p in fpoly]
allp = np.vstack(fpoly); lo = allp.min(0) - 0.02; hi = allp.max(0) + 0.02
S = 1600
scale = S / max(hi - lo)
W = int((hi[0] - lo[0]) * scale); H = int((hi[1] - lo[1]) * scale)
xs = lo[0] + (np.arange(W) + 0.5) / scale; ys = lo[1] + (np.arange(H) + 0.5) / scale
G = np.stack(np.meshgrid(xs, ys), -1).reshape(-1, 2)
inside = np.array([p.contains_points(G) for p in paths])  # F x N


def above(i, j):
    if i < j:
        return order.get((i, j), None)
    v = order.get((j, i), None)
    return None if v is None else (not v)


def cmp(i, j):
    a = above(i, j)
    if a is None:
        return 0
    return 1 if a else -1


Tinv = [np.linalg.inv(t) for t in T]
for view in ('top', 'bottom'):
    out = np.full((H * W, 3), 255, np.uint8)
    fid = np.full(H * W, -1, int)
    # group pixels by their covering-face bitmask
    w = (inside.astype(np.uint64) * (np.uint64(1) << np.arange(F, dtype=np.uint64))[:, None]) if F <= 64 else None
    key = w.sum(0)
    uk, inv = np.unique(key, return_inverse=True)
    for ki, kv in enumerate(uk):
        kv = int(kv)
        if kv == 0:
            continue
        s = [f for f in range(F) if (kv >> f) & 1]
        srt = sorted(s, key=functools.cmp_to_key(cmp))  # bottom .. top
        fid[inv == ki] = srt[-1] if view == 'top' else srt[0]
    np.save(f'{pref}_{view}_fid.npy', fid.reshape(H, W))
    for fi in range(F):
        idx = np.nonzero(fid == fi)[0]
        if len(idx) == 0:
            continue
        P = np.c_[G[idx], np.ones(len(idx))] @ Tinv[fi].T
        u, v = TF(P[:, 0], P[:, 1])
        px = np.c_[u * np.ones(len(P)), v * np.ones(len(P))]
        ix = np.clip((500 + px[:, 0] * 2000).astype(int), 0, img.shape[1] - 1)
        iy = np.clip((500 + px[:, 1] * 2000).astype(int), 0, img.shape[0] - 1)
        visible_front = (not flip[fi]) if view == 'top' else flip[fi]
        if INV:
            visible_front = not visible_front
        if visible_front:
            out[idx] = img[iy, ix]
        else:
            out[idx] = (235, 215, 190)  # back side of the paper (blank) tinted
    out = out.reshape(H, W, 3)
    # draw folded edges
    for fi in range(F):
        pts = ((fpoly[fi] - lo) * scale).astype(np.int32)
        cv2.polylines(out, [pts], True, (150, 150, 150), 1, cv2.LINE_AA)
    if view == 'bottom':
        out = out[:, ::-1]
    if len(sys.argv) > 6 and sys.argv[6] == 'upright':
        out = out[::-1, ::-1]
    cv2.imwrite(f'{pref}_{view}.png', out)
    print(view, 'faces visible:', sorted(set(fid[fid >= 0].tolist())))
