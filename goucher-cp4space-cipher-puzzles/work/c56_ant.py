"""Cipher 56 'Myrmecological madness': run Langton's ant backwards.

The black pixels of madness.png (palette index 0; the red fish below is a literal red herring)
are the trail of ONE Langton's ant (standard rule: on white turn right, on black turn left,
flip the cell, step forward).  Its last highway leaves the picture through the top edge, so
the ant is somewhere beyond the frame.  We

 1. run a reference ant from a blank grid for 30000 steps (it builds the usual period-104
    diagonal highway),
 2. find the rotation/offset that lays the reference highway exactly onto the picture's
    top highway (exact binary match of a 12x25 highway patch; rotation k=3, no reflection,
    so the chirality is the standard one),
 3. paste the reference highway above the frame (the picture's highway continues it
    without a single mismatch) and put the ant at the reference tip,
 4. undo the ant step by step.  The number of black cells falls from ~11000 to a minimum
    of 675 after 173626 reverse steps, and then rises again as the reversed ant starts a new
    mess.  The minimum state is a clean drawing: the text 'rho -> sigma' and the skeletal
    formula of flunitrazepam (Rohypnol).

Output: img/56_ant_reversed.png
"""
import os, numpy as np
from PIL import Image
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
a = np.array(Image.open(B + '/src/cp4space/img/56_madness.png'))
img = (a == 0)[:296].astype(np.uint8)          # rows >= 296 hold only the red fish
H, W = img.shape
DY = [-1, 0, 1, 0]; DX = [0, 1, 0, -1]          # N E S W, y downwards


def forward(n, size=1000):
    g = np.zeros((size, size), np.uint8); y = x = size // 2; d = 0
    for _ in range(n):
        d = (d + 1) % 4 if g[y, x] == 0 else (d - 1) % 4
        g[y, x] ^= 1; y += DY[d]; x += DX[d]
    return g, (y, x, d)


ref, (ty, tx, td) = forward(30000)
# a stretch of highway body in the reference (rows 500..511 hold highway only)
r0, c0 = 500, 450
patch = ref[r0:r0 + 12, c0:c0 + 25]
assert patch.sum() > 50
q = np.rot90(patch, 3)                          # q[i, j] = patch[11-j, i]
hits = [(y, x) for y in range(H - q.shape[0] + 1) for x in range(W - q.shape[1] + 1)
        if np.array_equal(img[y:y + q.shape[0], x:x + q.shape[1]], q)]
y0, x0 = min(hits)                               # the hit touching the top edge
print('highway patch hits (rot k=3):', hits[:4], '...')


def r2i(R, C):                                   # reference coords -> picture coords
    return y0 + (C - c0), x0 + (r0 + 11 - R)


M = 500
can = np.zeros((H + 2 * M, W + 2 * M), np.uint8); can[M:M + H, M:M + W] = img
for R, C in zip(*np.where(ref)):
    y, x = r2i(R, C)
    if y < 0:
        can[y + M, x + M] = 1
# consistency: the reference highway agrees with the picture in the top rows
chk = np.zeros_like(can)
for R, C in zip(*np.where(ref)):
    y, x = r2i(R, C)
    if 0 <= y < 16:
        chk[y + M, x + M] = 1
band = (slice(M, M + 16), slice(M + x0 - 30, M + x0 + 40))
print('mismatches between reference highway and picture (top 16 rows):', int((chk[band] != can[band]).sum()))

y, x = r2i(ty, tx); y += M; x += M; d = (td + 1) % 4   # rotation k=3 maps direction index d -> d+1
g = can.copy(); blk = int(g.sum()); best = (blk, 0, None)
for t in range(1, 190001):
    y -= DY[d]; x -= DX[d]
    v = g[y, x] ^ 1; g[y, x] = v; blk += 1 if v else -1
    d = (d - 1) % 4 if v == 0 else (d + 1) % 4
    if blk < best[0]:
        best = (blk, t, g.copy())
print('minimum black cells %d after %d reverse steps' % best[:2])
G = best[2]
ys, xs = np.where(G)
sub = G[ys.min() - 4:ys.max() + 5, xs.min() - 4:xs.max() + 5]
Image.fromarray(((1 - sub) * 255).astype(np.uint8)).resize((sub.shape[1] * 2, sub.shape[0] * 2), Image.NEAREST) \
    .save(B + '/img/56_ant_reversed.png')
print('saved img/56_ant_reversed.png', sub.shape)
