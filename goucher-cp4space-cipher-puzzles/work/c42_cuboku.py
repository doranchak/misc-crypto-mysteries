"""Cipher 42 "Sudoku II": a Sudoku on three faces of a cube ("Cuboku"); the red marks give the reading path.

Key image src/cp4space/img/42_cuboku.png, transcribed in src/ct/42_cuboku.txt (faces affine-rectified):
three visible faces, each 8x8 cells in four 4x4 blocks, numbers 1-16. Rules: every 4x4 block and every
16-cell line that crosses a cube edge (TOP row m + LEFT column m, TOP column m + RIGHT column m,
LEFT row m + RIGHT row m) contains 1..16. The 67 pink cells are the unknowns (67 = ciphertext length);
the givens alone have a unique solution (checked here by exhaustive search).

Each pink cell carries a mark 1, sqrt2 or sqrt5: the distance from that cell to the NEXT pink cell
(orthogonal step, diagonal step, knight's move). Within each face the marks define a unique Hamiltonian
path (top 20 cells, left 25, right 2 options of 22); the three paths join into one 67-cycle through
distance-1 steps across the cube edges (TOP(0,0)->LEFT(0,0), LEFT(1,7)->RIGHT(1,0), RIGHT(0,5)->TOP(7,5)).
Reading the solved values along the cycle from RIGHT(0,5) and subtracting them from the ciphertext letters
gives WELL DONE FOR COMPLETING THE PUZZLE THE PASSWORD FOR THE SECRET AREA IS FLANELLE.
Password "flanelle" (accepted by the oracle).
"""
import os, sys
sys.setrecursionlimit(10000)
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import qscore

CT = open(B + '/src/ct/42.txt').read().split()[0]
G, cur = {}, None
for line in open(B + '/src/ct/42_cuboku.txt'):
    line = line.strip()
    if not line or line.startswith('#'):
        continue
    if line in ('TOP', 'LEFT', 'RIGHT'):
        cur = line[0]; G[cur] = []
    else:
        G[cur].append(line.split())
cells = [(f, r, c) for f in 'TLR' for r in range(8) for c in range(8)]
units = [[(f, r, c) for r in range(br, br+4) for c in range(bc, bc+4)] for f in 'TLR' for br in (0, 4) for bc in (0, 4)]
for m in range(8):
    units.append([('T', m, c) for c in range(8)] + [('L', r, m) for r in range(8)])
    units.append([('T', r, m) for r in range(8)] + [('R', r, m) for r in range(8)])
    units.append([('L', m, c) for c in range(8)] + [('R', m, c) for c in range(8)])
given = {x: int(G[x[0]][x[1]][x[2]]) for x in cells if G[x[0]][x[1]][x[2]].isdigit()}
pink = [x for x in cells if x not in given]
mark = {x: G[x[0]][x[1]][x[2]] for x in pink}
print(len(pink), 'pink cells; ciphertext length', len(CT))
for u in units:
    vs = [given[x] for x in u if x in given]
    assert len(vs) == len(set(vs))

# --- solve the Sudoku (count solutions up to 2) ---
nbr = {x: set(y for u in units if x in u for y in u if y != x) for x in cells}
sols = []


def solve(v):
    free = [x for x in pink if x not in v]
    if not free:
        sols.append(dict(v)); return len(sols) >= 2
    cand = lambda x: [d for d in range(1, 17) if d not in {v[y] for y in nbr[x] if y in v}]
    x = min(free, key=lambda x: len(cand(x)))
    for d in cand(x):
        v[x] = d
        if solve(v):
            return True
        del v[x]
    return False


solve(dict(given))
print('solutions:', len(sols))
S = sols[0]

# --- the marks: distance to the next pink cell; paths inside each face, then join across edges ---
D2 = {'a': 1, 'b': 2, 'c': 5}
succ = {x: [y for y in pink if y[0] == x[0] and y != x and (x[1]-y[1])**2 + (x[2]-y[2])**2 == D2[mark[x]]] for x in pink}


def face_paths(f):
    P = [x for x in pink if x[0] == f]
    pin = {x: [y for y in P if x in succ[y]] for x in P}
    res = []

    def dfs(path, vis):
        if len(path) == len(P):
            res.append(list(path)); return
        for y in succ[path[-1]]:
            if y not in vis:
                vis.add(y); path.append(y)
                if all(any(p == y or p not in vis for p in pin[z]) for z in P if z not in vis):
                    dfs(path, vis)
                path.pop(); vis.discard(y)
    for s in P:
        dfs([s], {s})
    return res


# cross-edge neighbours at distance 1 (TOP (m,0)~LEFT (0,m); TOP (7,m)~RIGHT (0,m); LEFT (m,7)~RIGHT (m,0))
def edge_adjacent(x, y):
    pairs = {(('T', m, 0), ('L', 0, m)) for m in range(8)} | {(('T', 7, m), ('R', 0, m)) for m in range(8)} | \
            {(('L', m, 7), ('R', m, 0)) for m in range(8)}
    return (x, y) in pairs or (y, x) in pairs


P = {f: face_paths(f) for f in 'TLR'}
print('Hamiltonian paths per face:', {f: len(v) for f, v in P.items()})
cycles = []
for pt in P['T']:
    for pl in P['L']:
        for pr in P['R']:
            for order in ((pt, pl, pr), (pt, pr, pl)):
                seq = order[0] + order[1] + order[2]
                links = [(order[0][-1], order[1][0]), (order[1][-1], order[2][0]), (order[2][-1], order[0][0])]
                if all(mark[a] == 'a' and edge_adjacent(a, b) for a, b in links):
                    cycles.append(seq)
print('67-cycles consistent with every mark:', len(cycles))
cyc = cycles[0]
vals = [S[x] for x in cyc]
best = max(((qscore(p), st, p) for st in range(67)
            for p in [''.join(chr((ord(ch)-65 - v) % 26 + 65) for ch, v in zip(CT, vals[st:] + vals[:st]))]))
sc, st, plain = best
print('start at', cyc[st], 'score %.2f' % sc)
print(plain)
open(B + '/results/42_plain.txt', 'w').write(
    'Cipher 42 Sudoku II\nreading path (face,row,col) from the start: ' + ' '.join('%s%d%d' % x for x in cyc[st:] + cyc[:st]) +
    '\nkey (cell values): ' + ' '.join(map(str, vals[st:] + vals[:st])) + '\nplaintext = ciphertext - key:\n' + plain +
    '\nWELL DONE FOR COMPLETING THE PUZZLE THE PASSWORD FOR THE SECRET AREA IS FLANELLE\nPASSWORD: flanelle\n')
