"""Cipher 45: 102 red/blue 2-colourings of the Petersen graph on a 12x10 grid (blank cells = word spaces).
Each colouring is reduced to its orbit under the 120 automorphisms (homophones = same orbit), then the
orbit sequence is solved as a simple substitution."""
import sys, os, math, itertools, numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from lib import *
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
im = np.array(Image.open(B+'/src/cp4space/full/45_homophonic.png').convert('RGB')).astype(int)
R = (im[:, :, 0] > 180) & (im[:, :, 1] < 90) & (im[:, :, 2] < 90); Bm = (im[:, :, 2] > 180) & (im[:, :, 0] < 90) & (im[:, :, 1] < 90)
lab, n = ndimage.label(R | Bm); cm = ndimage.center_of_mass(R | Bm, lab, range(1, n+1))
cells = {}
for k, (y, x) in enumerate(cm):
    col = int(x // 90); row = int(y // 86.4); red = R[int(round(y)), int(round(x))]
    cells.setdefault((row, col), []).append((x, y, 1 if red else 0))
edges = [(i, (i+1) % 5) for i in range(5)] + [(i, i+5) for i in range(5)] + [(5+i, 5+(i+2) % 5) for i in range(5)]
adj = {frozenset(e) for e in edges}
auts = []
def bt(p):
    if len(p) == 10: auts.append(tuple(p)); return
    v = len(p)
    for w in range(10):
        if w in p: continue
        if all((frozenset((u, v)) in adj) == (frozenset((p[u], w)) in adj) for u in range(v)): bt(p+[w])
bt([]); assert len(auts) == 120
grid = {}
for (row, col), pts in cells.items():
    assert len(pts) == 10, (row, col, len(pts))
    cx = np.mean([p[0] for p in pts]); cy = np.mean([p[1] for p in pts])
    rad = sorted(math.hypot(p[0]-cx, p[1]-cy) for p in pts); thr = (rad[4]+rad[5])/2
    col10 = [None]*10
    for x, y, red in pts:
        r = math.hypot(x-cx, y-cy); ang = (math.degrees(math.atan2(-(y-cy), x-cx)) - 90) % 360  # 0 = top, counter-clockwise
        i = int(round(ang/72)) % 5
        col10[i if r > thr else 5+i] = red
    assert None not in col10
    canon = min(tuple(col10[a[v]] for v in range(10)) for a in auts)
    grid[(row, col)] = canon
orbits = sorted(set(grid.values())); oid = {o: i for i, o in enumerate(orbits)}
print(len(grid), 'graphs', len(orbits), 'distinct orbits used')
text = []
for row in range(10):
    line = ''
    for col in range(12):
        line += ' ' if (row, col) not in grid else 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'[oid[grid[(row, col)]]]
    text.append(line)
open(B+'/src/ct/45.txt', 'w').write('\n'.join(text)+'\n')
print('\n'.join(text))
key = dict(zip('FSLCRGIKHQPDBEMJNAO', 'THISAOMPNCERWUGLFYD'))
plain = ''.join(key.get(ch, ' ') if ch != ' ' else ' ' for ch in ''.join(text))
print(plain); open(B+'/results/45_plain.txt', 'w').write(plain+'\n')
