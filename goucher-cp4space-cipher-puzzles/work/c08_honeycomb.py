"""Cipher 8 'Honeycomb' - first layer (a planted decoy), real layer still open.

Transcription: src/ct/08.txt (268 lettered dark cells, 48 connector bars, 51 ants).
Method:
  * The dark cells form one long track.  Join dark cells that touch, and also the pairs joined
    by a connector bar (the bars hop over one light cell).  The result is one connected graph
    of 267 cells (plus a lone 'N' at (-3,19)); 233 cells have degree 2, the rest are small
    triangles.
  * The graph has exactly one Hamiltonian cycle (depth-first search, every connector must be
    used).  Its 267 letters have a strong period-3 index of coincidence (1.58 against 1.30
    overall), and a Vigenere decryption with key BEE gives a circular English text.
  * That text says it is a decoy: "...this message does not contain the password ... you
    foolishly assumed...", and tells the solver to think "around the problem".  The 4 blue
    connectors sit exactly at the decoy's clause breaks (after PUZZLE, PROBLEM, PASSWORD, BEE).
Second layer (found 2026-12-26), "thinking AROUND the problem":
  * Take the dark cells on the outer border of the hexagonal board (hex distance 15 from the
    centre cell (0,15)) and read them anticlockwise, using each cell's DECOY letter (ciphertext
    minus its BEE key letter).  The 27 border cells read, cyclically,
        THE RED AND THE GREEN BEES FOLLOW
    The decoy text was evidently written so that its letters on the border spell this.
  * It describes the insects: every red and every green "bee" looks (along its heading, in one of
    12 directions, flying over letters) at another bee of a different colour - red at green or
    blue, green at red or blue, never at its own colour and never at nothing - so the 34 red and
    green bees form alternating red/green follower chains that end at blue bees (9 of the 17
    blue bees have followers).  Blue bees are the only ones whose line of sight can end at the
    board edge.  How the blue bees (or the chains) give the password is still open.
Output: results/08_decoy.txt, results/08_border.txt
"""
import os, sys
from collections import defaultdict
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import vig_solve, vig_dec, qscore, ioc
sys.setrecursionlimit(100000)

cells, conns, ants, sec = {}, [], [], None
for line in open(B + '/src/ct/08.txt'):
    line = line.strip()
    if not line or line.startswith('#'): continue
    if line.startswith('['): sec = line; continue
    f = line.split()
    if sec == '[cells]': cells[(int(f[0]), int(f[1]))] = f[2]
    elif sec == '[connectors]': conns.append(((int(f[0]), int(f[1])), (int(f[2]), int(f[3])), f[4]))
    elif sec == '[ants]': ants.append(((int(f[0]), int(f[1])), f[2], int(f[3])))
print(len(cells), 'lettered cells,', len(conns), 'connectors,', len(ants), 'ants')

NB = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1)]
nbr = defaultdict(set)
for (q, r) in cells:
    for dq, dr in NB:
        if (q + dq, r + dr) in cells: nbr[(q, r)].add((q + dq, r + dr))
conn_edges = set()
for a, b, col in conns:
    nbr[a].add(b); nbr[b].add(a); conn_edges.add(frozenset((a, b)))
nodes = [k for k in cells if nbr[k]]
print('graph cells:', len(nodes), ' isolated:', [(k, cells[k]) for k in cells if not nbr[k]])

# Hamiltonian cycle through all graph cells; a connector at a cell must be used
start = (6, 18); N = len(nodes); sols = []
def dfs(path, seen):
    if sols: return
    cur = path[-1]
    if len(path) == N:
        if start in nbr[cur]: sols.append(list(path))
        return
    for y in sorted(nbr[cur]):
        if y in seen: continue
        ok = all(not (frozenset((cur, z)) in conn_edges and z != y and (len(path) < 2 or z != path[-2]))
                 for z in nbr[cur]) or len(path) < 2
        if not ok: continue
        seen.add(y); path.append(y); dfs(path, seen); seen.discard(y); path.pop()
dfs([start], {start})
cyc = sols[0]
s = ''.join(cells[k] for k in cyc)
print('cycle letters:', s)
print('IoC %.2f; mean IoC of 3 columns %.2f' % (ioc(s), sum(ioc(s[i::3]) for i in range(3)) / 3))
best = max((vig_solve(t, maxp=6)[0] + (d,) for d, t in (('fwd', s), ('rev', s[::-1]))), key=lambda r: r[0])
score, mode, p, key, pt, d = best
print('best periodic key:', mode, key, d, round(score, 2))
i = pt.find('YOUFOOLISHLY'); pt = pt[i:] + pt[:i]    # the text is circular; start at its first sentence
print(pt)
open(B + '/results/08_decoy.txt', 'w').write(
    'Cipher 8 first layer: letters along the unique Hamiltonian cycle of the track, Vigenere key BEE\n'
    '(period-3 key %s, %s direction). Circular text, here started at YOU FOOLISHLY:\n%s\n' % (key, d, pt))

# ---- second layer: the border message ----
import math
C0 = (0, 15)
def hexd(c): dq, dr = c[0] - C0[0], c[1] - C0[1]; return max(abs(dq), abs(dr), abs(dq + dr))
def xy(c): return 27.727 * c[0], -(16.019 * c[0] + 32.025 * c[1])     # y up
pos = {c: i for i, c in enumerate(cyc)}
keyc = {c: key[(i) % len(key)] for i, c in enumerate(cyc)}
dec = {c: chr((ord(cells[c]) - ord(keyc[c])) % 26 + 65) for c in cyc}
assert ''.join(dec[c] for c in cyc) == vig_dec(s, key)
border = sorted((c for c in cyc if hexd(c) == 15),
                key=lambda c: math.atan2(xy(c)[1] - xy(C0)[1], xy(c)[0] - xy(C0)[0]) % (2 * math.pi))
btxt = ''.join(dec[c] for c in border)
j = btxt.find('THE'); btxt = btxt[j:] + btxt[:j]
print('border cells (anticlockwise), decoy letters:', btxt)
# ---- the follow structure of the bees ----
V = {330: (1, 0), 30: (1, -1), 90: (0, -1), 150: (-1, 0), 210: (-1, 1), 270: (0, 1),     # to a neighbour
     0: (2, -1), 60: (1, -2), 120: (-1, -1), 180: (-2, 1), 240: (-1, 2), 300: (1, 1)}   # across a vertex
board = {(q, r) for q in range(-20, 21) for r in range(-10, 45) if hexd((q, r)) <= 15}
antat = {a[0]: a for a in ants}
def looks_at(p, h):
    v, c = V[h], p
    while True:
        c = (c[0] + v[0], c[1] + v[1])
        if c not in board: return None
        if c in antat: return c
follows = {}
for p, col, h in ants:
    t = looks_at(p, h)
    if col != 'blue':
        assert t is not None and antat[t][1] != col, (p, col)     # red/green always follow a bee of another colour
        follows[p] = t
def chain(p):
    out = [p]
    while antat[out[-1]][1] != 'blue': out.append(follows[out[-1]])
    return out
lines = []
for p, col, h in ants:
    if col != 'blue' and not any(follows.get(q) == p for q in follows):      # chain tails
        ch = chain(p)
        lines.append(' -> '.join('%s%s' % (antat[q][1][0], q) for q in ch))
print('follower chains (tail -> blue leader):'); print('\n'.join(lines))
open(B + '/results/08_border.txt', 'w').write(
    'Cipher 8 second layer ("thinking around the problem"): the dark cells on the outer border of the\n'
    'board, read anticlockwise, decoy letter (ciphertext minus BEE key) of each cell, circular:\n%s\n'
    '= THE RED AND THE GREEN BEES FOLLOW\n\n'
    'Every red/green bee looks at a bee of another colour (flying over letters); the chains end at blue bees:\n%s\n'
    'Third layer (what the blue bees encode) not found.\n' % (btxt, '\n'.join(lines)))
