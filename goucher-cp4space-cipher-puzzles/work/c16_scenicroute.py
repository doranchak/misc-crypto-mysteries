"""Cipher 16 (The scenic route): a 'turnary' (turn + ternary) turtle path.

src/cp4space/full/16_scenicroute.png is one long path of 292 straight segments, all the same length (about 33 px),
with a dot at each vertex. At every vertex the path turns about +64 degrees, 0 or -64 degrees, which gives one trit.
The seven semaphore figures stand on the path. Read from the end at (261,1221) they spell T U R N A R Y
('turnary'), which says where to start and how to read it.

Method:
1. Dots are local maxima of a 3x3 darkness sum (> 6), away from the flags and the black bodies of the figures.
2. Two dots are joined if they are 30-36.5 px apart and the straight line between them is dark the whole way.
3. One vertex is hidden under the 'N' figure's feet (699,1068). It is added by hand.
4. Two dots are visited twice, which leaves 4 ways to pair up their segments. Every pairing that keeps all turns in
   {-64, 0, +64} is decoded, and the best quadgram score wins (only one of them reads cleanly).
5. Walk from the T end: right turn = 0, straight = 1, left turn = 2. Each group of 3 trits is a base-3 number,
   0 = space, 1-26 = A-Z.
"""
import os, sys, math, itertools, collections
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import qscore

B = os.path.dirname(os.path.abspath(__file__)) + '/..'
im = np.array(Image.open(B + '/src/cp4space/full/16_scenicroute.png').convert('RGB')).astype(float)
gray = im.mean(axis=2); d = np.clip((255 - gray) / 255, 0, 1)

# 1. dots
flags = (im[..., 0] > 180) & (im[..., 2] < 100)
bodies = ndimage.binary_opening(gray < 100, structure=np.ones((4, 4)))
excl = ndimage.binary_dilation(flags | bodies, iterations=3)
s = ndimage.uniform_filter(d, size=3) * 9
peaks = (s == ndimage.maximum_filter(s, size=5)) & (s > 6.0) & ~excl
P = []
for y, x in zip(*np.nonzero(peaks)):
    w = d[y - 2:y + 3, x - 2:x + 3]; yy, xx = np.mgrid[y - 2:y + 3, x - 2:x + 3]
    P.append((float((w * xx).sum() / w.sum()), float((w * yy).sum() / w.sum())))

# 2. unit-length segments
def dark_line(a, b):
    (x0, y0), (x1, y1) = a, b; m = max(int(math.dist(a, b)), 2); v = []
    for i in range(1, m):
        t = i / m; xi, yi = int(round(x0 + t * (x1 - x0))), int(round(y0 + t * (y1 - y0)))
        v.append(d[yi - 1:yi + 2, xi - 1:xi + 2].max())
    return (np.array(v) > 0.2).mean() > 0.97
adj = collections.defaultdict(set)
for i in range(len(P)):
    for j in range(i + 1, len(P)):
        if 30 <= math.dist(P[i], P[j]) <= 36.5 and dark_line(P[i], P[j]):
            adj[i].add(j); adj[j].add(i)

# 3. vertex hidden under the N figure
nid = lambda x, y: min(adj, key=lambda i: math.dist(P[i], (x, y)))
foot = len(P); P.append((699.0, 1068.0))
for k in (nid(673, 1090), nid(728, 1083)): adj[foot].add(k); adj[k].add(foot)
start = nid(261, 1221)          # the T end of the path
print(len(adj), 'vertices,', sum(len(v) for v in adj.values()) // 2, 'segments')

# 4. walk, trying each pairing at vertices with 4 segments
def walk(pairing):
    used = set(); seq = [start]; prev = None; cur = start
    while True:
        nb = [j for j in adj[cur] if frozenset((cur, j)) not in used]
        if prev is not None and cur in pairing:
            nb = [b for p in pairing[cur] if prev in p for b in p if b != prev and frozenset((cur, b)) not in used]
        if not nb: return seq
        if len(nb) > 1: return None
        used.add(frozenset((cur, nb[0]))); prev, cur = cur, nb[0]; seq.append(cur)

A = ' ABCDEFGHIJKLMNOPQRSTUVWXYZ'
quads = [i for i in adj if len(adj[i]) == 4]
choices = []
for i in quads:
    ns = sorted(adj[i]); choices.append([(i, [(ns[0], b), tuple(x for x in ns[1:] if x != b)]) for b in ns[1:]])
results = []
for combo in itertools.product(*choices):
    seq = walk(dict(combo))
    if not seq or len(seq) - 1 != sum(len(v) for v in adj.values()) // 2: continue
    pts = [P[i] for i in seq]
    dirs = [math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0])) for a, b in zip(pts, pts[1:])]
    turns = [((d2 - d1 + 180) % 360) - 180 for d1, d2 in zip(dirs, dirs[1:])]
    if any(20 < abs(t) < 50 or abs(t) > 80 for t in turns): continue
    trits = ''.join('0' if t < -30 else ('2' if t > 30 else '1') for t in turns)   # right=0, straight=1, left=2
    plain = ''.join(A[int(trits[k:k + 3], 3)] for k in range(0, len(trits) - 2, 3))
    results.append((qscore(plain), trits, plain))
score, trits, plain = max(results)
print(len(trits), 'turns:', trits)
print(plain)
open(B + '/results/16_plain.txt', 'w').write(plain + '\n')
