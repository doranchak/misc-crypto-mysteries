# Fold the plate map onto the period lattice <(-18,3),(9,18)> and read 3x3 super-triangles (9 cells each).
# NOTE: exploratory. Cells inside a super-triangle are ordered by (centroid y, x), which separates up/down cells
# of a row; decode.py uses the report's order (row by row, left to right). Glyph partition is identical.
import sys, json
import numpy as np
from collections import Counter, defaultdict
PL = sys.argv[1]
cls = {(a, b, up): c for a, b, up, c in json.load(open(PL))}
v1, v2 = np.array([-18, 3]), np.array([9, 18])
M = np.array([v1, v2]).T; Mi = np.linalg.inv(M)
def canon(a, b):
    x, y = Mi @ np.array([a, b])
    i, j = int(np.floor(x + 1e-9)), int(np.floor(y + 1e-9))
    r = np.array([a, b]) - i * v1 - j * v2
    return int(r[0]), int(r[1])
tile = defaultdict(set)
for (a, b, up), c in cls.items():
    ca, cb = canon(a, b); tile[(ca, cb, up)].add(c)
print('tile cells seen', len(tile), 'of', 2 * 351, 'conflicts', sum(1 for v in tile.values() if len(v) > 1))
T = {k: next(iter(v)) for k, v in tile.items() if len(v) == 1}
def get(a, b, up):
    ca, cb = canon(a, b); return T.get((ca, cb, up))
# super-triangles of side 3 with origin offset (oa, ob)
# small cells inside big up-triangle U(A,B): lattice pts (3A+oa .. ) ; enumerate small tris whose all vertices in big tri
def small_in_big(A, B, up, oa, ob):
    # big triangle vertices in small-lattice coords
    if up: V = [(3 * A, 3 * B + 3), (3 * A + 3, 3 * B + 3), (3 * A + 3, 3 * B)]
    else:  V = [(3 * A, 3 * B), (3 * A + 3, 3 * B), (3 * A, 3 * B + 3)]
    V = [(p + oa, q + ob) for p, q in V]
    out = []
    # barycentric test using centroids
    import itertools
    P = lambda p, q: np.array([p + q / 2, q * np.sqrt(3) / 2])
    VV = [P(*v) for v in V]
    def inside(pt):
        d = []
        for k in range(3):
            a_, b_ = VV[k], VV[(k + 1) % 3]
            d.append((b_[0] - a_[0]) * (pt[1] - a_[1]) - (b_[1] - a_[1]) * (pt[0] - a_[0]))
        return all(x > 0 for x in d) or all(x < 0 for x in d)
    for b in range(min(q for _, q in V) - 1, max(q for _, q in V) + 1):
        for a in range(min(p for p, _ in V) - 4, max(p for p, _ in V) + 4):
            for u in (1, 0):
                W = [(a, b + 1), (a + 1, b + 1), (a + 1, b)] if u else [(a, b), (a + 1, b), (a, b + 1)]
                c = sum(P(*w) for w in W) / 3
                if inside(c): out.append((a, b, u, c))
    # order cells: by row (y) then x
    out.sort(key=lambda t: (round(t[3][1], 3), t[3][0]))
    return [(a, b, u) for a, b, u, _ in out]
for oa in range(3):
    for ob in range(3):
        pats = Counter(); missing = 0
        for A in range(-15, 15):
            for B in range(-2, 9):
                for up in (1, 0):
                    cells = small_in_big(A, B, up, oa, ob)
                    assert len(cells) == 9, len(cells)
                    bits = [get(*c) for c in cells]
                    if None in bits: missing += 1; continue
                    pats[(up, tuple(bits))] += 1
        # each glyph counted multiple times (copies); count distinct patterns
        print(oa, ob, 'distinct up/down patterns', len(pats), 'missing', missing)

# ---- read one horizontal row of super-triangles with the best offset ----
oa, ob = 1, 0
def glyph(A, B, up):
    return tuple(get(*c) for c in small_in_big(A, B, up, oa, ob))
def rot180(bits):
    return tuple(reversed(bits))
def vflip(bits, up):
    # rows of an up big-triangle: [1],[3],[5]; down: [5],[3],[1]; vertical flip keeps x order within rows
    rows = [bits[0:1], bits[1:4], bits[4:9]] if up else [bits[0:5], bits[5:8], bits[8:9]]
    return tuple(x for r in reversed(rows) for x in r)
row = []
for A in range(0, 39):
    for up in (0, 1):   # within a rhombus unit: order left-to-right
        row.append((A, up, glyph(A, 0, up)))
# determine left-to-right order: down big tri (A,0) spans x from 3A..3A+3 at top; up big tri (A,0) apex at 3A+3
for name, f in [('rot180', lambda g, up: g if up else rot180(g)), ('vflip', lambda g, up: g if up else vflip(g, up)), ('none', lambda g, up: g)]:
    canonp = [f(g, up) for A, up, g in row]
    print(name, 'distinct', len(set(canonp)))
canonp = [g if up else rot180(g) for A, up, g in row]
order = {}
s = ''
for g in canonp:
    if g not in order: order[g] = chr(65 + len(order))
    s += order[g]
print(s)
print(Counter(s).most_common())
json.dump(dict(offset=[oa, ob], row=[[A, up, list(g)] for A, up, g in row]), open(sys.argv[1].replace('plates.json', 'row.json'), 'w'))
