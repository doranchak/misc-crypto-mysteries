# Final decoder: plate map -> super-triangle glyphs -> slots -> plaintext; writes results/decoded.json
import sys, json
import numpy as np
from collections import Counter, defaultdict
PL, GRID, OUT = sys.argv[1:4]
G = json.load(open(GRID)); y0, h, x0, s = G['y0'], G['h'], G['x0'], G['s']
cls = {(a, b, up): c for a, b, up, c in json.load(open(PL))}
PX = lambda p, q: (x0 + p * s + q * s / 2, y0 + q * h)
OA, OB = 1, 0                      # super-triangle grid offset (small-lattice units)
L = 78                             # slots in one horizontal row (39 rhombi)
SHIFT = 6                          # row B+1 = row B advanced by 6 rhombi (12 slots); period vectors (-6,1),(3,6)
START = 13                         # slot of the first plaintext letter

def small_cells(A, B, up):
    """the 9 small triangles of super-triangle (A,B,up), in reading order (rows top->bottom, left->right)"""
    pa, pb = 3 * A + OA, 3 * B + OB
    out = []
    if up:   # apex (pa+3,pb), base row pb+3 from pa..pa+3
        for r in range(3):           # r = small row inside, 0 = top
            b = pb + r
            # row r has 2r+1 cells: ups at a = pa+3-r-1+k ... derive from vertices
            ups = [(pa + 2 - r + k, b, 1) for k in range(r + 1)]
            downs = [(pa + 3 - r + k, b, 0) for k in range(r)]
            row = sorted(ups + downs, key=lambda t: cx(t))
            out += row
    else:    # top edge (pa,pb)-(pa+3,pb), bottom vertex (pa,pb+3)
        for r in range(3):
            b = pb + r
            downs = [(pa + k, b, 0) for k in range(3 - r)]
            ups = [(pa + k - 1, b, 1) for k in range(1, 3 - r)]
            row = sorted(ups + downs, key=lambda t: cx(t))
            out += row
    return out

def verts(t):
    a, b, up = t
    V = [(a, b + 1), (a + 1, b + 1), (a + 1, b)] if up else [(a, b), (a + 1, b), (a, b + 1)]
    return [PX(*v) for v in V]

def cx(t):
    return sum(v[0] for v in verts(t)) / 3

def big_verts(A, B, up):
    pa, pb = 3 * A + OA, 3 * B + OB
    V = [(pa, pb + 3), (pa + 3, pb + 3), (pa + 3, pb)] if up else [(pa, pb), (pa + 3, pb), (pa, pb + 3)]
    return [PX(*v) for v in V]

def slot(A, B, up):
    return (2 * ((A + SHIFT * B) % (L // 2)) + up) % L

def canon(bits, up):
    return tuple(bits) if up else tuple(reversed(bits))   # down glyph = up glyph rotated 180 deg

inst = []
per_slot = defaultdict(list)
for B in range(-3, 12):
    for A in range(-25, 25):
        for up in (0, 1):
            cells = small_cells(A, B, up)
            assert len(cells) == 9
            bits = [cls.get(c) for c in cells]
            bv = big_verts(A, B, up)
            cxy = np.mean(bv, 0)
            if not (40 < cxy[0] < 1120 and 40 < cxy[1] < 1130):
                continue
            if all(b is None for b in bits):
                continue
            full = None not in bits
            sl = slot(A, B, up)
            g = canon([(-1 if b is None else b) for b in bits], up)
            inst.append(dict(A=A, B=B, up=up, slot=sl, full=full, bits=g, verts=[[round(x, 2), round(y, 2)] for x, y in bv]))
            if full: per_slot[sl].append(g)
# consistency per slot
bad = [sl for sl, gs in per_slot.items() if len(set(gs)) > 1]
print('slots with full copies', len(per_slot), 'inconsistent', bad)
print('copies per slot: min', min(len(v) for v in per_slot.values()), 'max', max(len(v) for v in per_slot.values()),
      'total full instances', sum(len(v) for v in per_slot.values()))
# partial instances must agree with their slot's glyph
pbad = 0
for it in inst:
    ref = per_slot[it['slot']][0]
    if any(b != -1 and b != r for b, r in zip(it['bits'], ref)): pbad += 1
print('partial/full disagreements', pbad)
row = [per_slot[(START + i) % L][0] for i in range(L)]
PT = 'IGOOUTSIDEANDTHESUNDOESNTSHINETHERESTHUNDERINMYSTEPSMAKETHEDEADCOMEBACKTOLIFE'
assert len(PT) == L - 1
# key from the known plaintext (check it's a consistent 1:1 substitution)
key = {}; inv = {}
for g, ch in zip(row, PT):
    assert key.setdefault(g, ch) == ch and inv.setdefault(ch, g) == g
print('blank 78th glyph', row[-1], '-> same as', key.get(row[-1]))
# order symbols by first appearance (solver's A,B,C... transcript)
first = {}
for g in row[:-1]:
    if g not in first: first[g] = chr(65 + len(first))
trans = ''.join(first[g] for g in row[:-1])
print(trans)
print('matches u/No-Jeweler-9809 transcript:', trans == 'ABCCDEFAGHIJGEKHFDJGCHFJEFKAJHEKHLHFEKDJGHLAJMNFEHOFMIPHEKHGHIGQCMHRIQPECSATH')
for it in inst:
    it['msg'] = (it['slot'] - START) % L
    it['bits'] = list(it['bits'])
json.dump(dict(grid=G, offset=[OA, OB], L=L, shift=SHIFT, start=START, plaintext=PT,
               row=[list(g) for g in row], transcript=trans,
               key={ch: ''.join(map(str, g)) for g, ch in key.items()},
               symbol_of={ch: first[g] for g, ch in key.items()},
               plates=[[a, b, up, c, [[round(x, 2), round(y, 2)] for x, y in verts((a, b, up))]] for (a, b, up), c in cls.items()],
               instances=inst), open(OUT, 'w'))
print('wrote', OUT, len(inst), 'instances')
