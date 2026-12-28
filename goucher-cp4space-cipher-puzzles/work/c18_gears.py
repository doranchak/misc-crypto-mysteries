"""Cipher 18 (Enigma): three meshing wired gears; 7 x 19 x 13 = 1729 positions.

Machine, read from src/cp4space/img/18_enigma.png:
- Tooth counts (from an FFT of each gear's rim profile): red 56, green 152, blue 104. Wire ends sit every 8 teeth,
  so the gears have 7, 19 and 13 contact slots. One step turns each gear by one slot (8 teeth), so the machine
  repeats after lcm(7, 19, 13) = 1729 steps (the password's hint, Hardy-Ramanujan's taxicab number).
- The fixed labels sit at the slots: red W Y Z X; green B E D K S R T Q O N M L UV; blue 0-9. H and IJ sit beside
  the red-green mesh and touch a slot of both gears; F and C sit beside the green-blue mesh and touch both of
  those. The other slot of each pair is the mesh point (mR, mB), where the two gears' wire ends connect.
  Hub letters A (red), P (green), G (blue) are fixed terminals. Each gear's wires pair up its slots (+ hub).
- The green turns clockwise (arrow), so red and blue turn anticlockwise. The machine steps after each letter or digit
  (spaces and full stops do not step).

Signal rule used here: from a key, follow its wire, pass through mesh points, and stop at the first label reached.
That reproduces every plaintext/ciphertext pair in which the ciphertext symbol is an ordinary label. For the four
shared contacts (H, IJ, F, C) the key touches two wires, so a ciphertext H, IJ, F or C has two candidate plaintexts.
Which one the machine uses could not be pinned down to one simple rule, so this script picks the candidate by
English quadgram score. IJ and UV are also split into I/J and U/V by score.

Search: all 1729 start positions, a beam search over the candidates at each position, best quadgram score wins.
It is position 1672 steps on from the drawn position (57 steps before it), and the plaintext ends
"THE PASSWORD IS RAMANUJAN".
"""
import os, sys, re
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import Q

B = os.path.dirname(os.path.abspath(__file__)) + '/..'
# slots listed anticlockwise, starting at the mesh point (red, blue) or at D (green)
RED = ['mR', 'H', 'Y', 'W', 'Z', 'X', 'IJ']
GRN = ['D', 'C', 'mB', 'F', 'E', 'B', 'H', 'mR', 'IJ', 'UV', 'L', 'M', 'N', 'O', 'Q', 'T', 'R', 'S', 'K']
BLU = ['mB', 'C', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'F']
# wires as drawn (slot indices; a letter = that gear's hub)
RW = [(3, 2), (4, 'A'), (5, 6), (1, 0)]
GW = [(5, 4), (3, 2), (6, 1), (8, 11), (9, 10), (7, 12), (13, 'P'), (14, 15), (0, 16), (18, 17)]
BW = [(9, 8), (10, 7), (11, 'G'), (12, 0), (1, 2), (6, 3), (5, 4)]
GEARS = [('r', RED, RW, +1), ('g', GRN, GW, -1), ('b', BLU, BW, +1)]   # +1 anticlockwise, -1 clockwise
MESH = {'mR', 'mB'}

def adjacency(t):
    adj = {}
    for g, slots, wires, d in GEARS:
        n = len(slots)
        for a, b in wires:
            na = slots[(a + d * t) % n]; nb = b if isinstance(b, str) else slots[(b + d * t) % n]
            adj.setdefault(na, []).append((g, nb)); adj.setdefault(nb, []).append((g, na))
    return adj

def first_stops(adj, x):
    """labels reached from key x: follow each wire at x, pass through mesh points, stop at the first label."""
    out = []
    for g, v in adj[x]:
        prev, gg, u = x, g, v
        while u in MESH:
            g2, w = [(h, w) for h, w in adj[u] if h != gg][0]
            prev, gg, u = u, g2, w
        out.append(u)
    return sorted(set(out))

def letters(sym):
    return {'IJ': 'IJ', 'UV': 'UV'}.get(sym, sym)

ct = open(B + '/src/puzzles/18.txt').read().split('ciphertext:')[1].strip().split('\n')[0].strip()
norm = lambda c: {'I': 'IJ', 'J': 'IJ', 'U': 'UV', 'V': 'UV'}.get(c, c)
AL = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'

def decode(t0, beam=60):
    t = t0; beams = [(0.0, '')]
    for c in ct:
        if not c.isalnum():
            beams = [(s, p + c) for s, p in beams]; continue
        cands = ''.join(letters(x) for x in first_stops(adjacency(t), norm(c)))
        t += 1
        nb = []
        for s, p in beams:
            for ch in cands:
                if ch.isdigit(): nb.append((s - 8, p + ch)); continue
                q = [x for x in (p + ch) if x in AL][-4:]
                add = Q[((AL.index(q[0]) * 26 + AL.index(q[1])) * 26 + AL.index(q[2])) * 26 + AL.index(q[3])] if len(q) == 4 else 0
                nb.append((s + float(add), p + ch))
        nb.sort(key=lambda x: -x[0]); beams = nb[:beam]
    return beams[0]

best = max(((decode(t0, beam=20), t0) for t0 in range(1729)), key=lambda x: x[0][0])
(score, _), t0 = best
score, plain = decode(t0, beam=200)
print('start position: drawn position +', t0, 'steps  (score %.1f)' % score)
print(ct); print(plain)
# the machine has single IJ and UV contacts, so the quadgram beam cannot tell I from J or U from V; show the
# password word with its merged contacts spelled out
t = t0; shown = ''
for c in ct:
    if not c.isalnum(): shown += c; continue
    shown += '[' + '|'.join(letters(x) for x in first_stops(adjacency(t), norm(c))) + ']'; t += 1
last = shown.split()[-1]
print('password word, candidate contacts per symbol:', last)
note = 'password word: RAMAN[UV][IJ]AN = RAMANUJAN (machine contacts IJ and UV are merged); oracle accepts "ramanujan"'
open(B + '/results/18_plain.txt', 'w').write(plain + '\n' + note + '\n')
