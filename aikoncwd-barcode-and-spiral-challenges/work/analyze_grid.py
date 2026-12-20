"""Analyse the 224x224 GIF: module size, XOR structure, row/column barcodes."""
import sys, json
import numpy as np
from PIL import Image

src = sys.argv[1]
out = sys.argv[2]
im = Image.open(src)
print("format", im.format, im.info, "frames", getattr(im, "n_frames", 1), "mode", im.mode, "size", im.size)
print("palette", im.getpalette()[:6])
a = np.array(im.convert("L")) < 128          # True = black
H, W = a.shape
# module size: smallest run length over all rows/cols
def runs(v):
    r, c = [], 1
    for i in range(1, len(v)):
        if v[i] == v[i-1]: c += 1
        else: r.append(c); c = 1
    r.append(c); return r
allr = []
for y in range(H): allr += runs(a[y])
for x in range(W): allr += runs(a[:, x])
print("min run px", min(allr), "run lengths px set", sorted(set(allr)))
m = min(allr)
# check that each m x m block is uniform
blocks = a.reshape(H//m, m, W//m, m)
uni = (blocks.all(axis=(1,3)) | (~blocks).all(axis=(1,3))).all()
print("module", m, "px; all blocks uniform:", bool(uni))
g = blocks[:, 0, :, 0].astype(int)       # module grid, 1 = black
N = g.shape[0]
print("grid", g.shape, "black fraction", g.mean().round(3))
top = g[0]; left = g[:, 0]
# test g[y][x] == top[x] ^ left[y] ^ c
for c in (0, 1):
    pred = (top[None, :] ^ left[:, None] ^ c)
    print("XOR model c=%d mismatches:" % c, int((pred != g).sum()))
# The image's own rows: row y is either top or NOT top
rows_eq = [int((g[y] == top).all()) for y in range(N)]
rows_inv = [int((g[y] != top).all()) for y in range(N)]
print("every row = top or ~top:", all(rows_eq[y] or rows_inv[y] for y in range(N)))
print("bottom row == top row:", bool((g[-1] == g[0]).all()), " right col == left col:", bool((g[:, -1] == g[:, 0]).all()))
print("transpose equal?", bool((g == g.T).all()))
s = lambda v: "".join(map(str, v))
print("top  ", s(top))
print("left ", s(left))
json.dump({"module_px": m, "N": N, "top": s(top), "left": s(left),
           "grid": [s(r) for r in g]}, open(out, "w"), indent=1)
