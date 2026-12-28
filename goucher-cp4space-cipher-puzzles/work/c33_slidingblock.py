"""Cipher 33 (Puzzling II): sliding-block puzzle positions as letters.

The image shows a 4x4 sliding-block puzzle whose cells are numbered 3 2 1 0 / 7 6 5 4 / 11 10 9 8 / 15 14 13 12,
with start position "1 = V" and end position "218 = R". In both, the two empty cells add up to the letter number:
7+15 = 22 = V and 6+12 = 18 = R. So the k-th position along an optimal solution gives the letter whose number is
the sum of the two empty cells (27 = '.', 28 = ',', 29 = space).

Pieces: five red 1x1, one green L-tromino, two yellow horizontal dominoes, one orange vertical domino (pieces of one
colour are interchangeable). A BFS with "one piece, one cell" moves finds the 217-move optimum. There are many optimal
solutions, so the script keeps every state on some shortest path, grouped by depth. Every number in the ciphertext
lands on a depth where all optimal paths agree on the blank sum, which gives a unique plaintext.
"""
import os, re
from collections import deque, defaultdict

B = os.path.dirname(os.path.abspath(__file__)) + '/..'

def lab(r, c): return 4 * r + (3 - c)

start = [('R', ((0, 0),)), ('R', ((0, 1),)), ('R', ((0, 3),)), ('R', ((1, 1),)), ('R', ((2, 2),)),
         ('L', ((0, 2), (1, 2), (1, 3))), ('H', ((2, 0), (2, 1))), ('H', ((3, 1), (3, 2))), ('V', ((2, 3), (3, 3)))]
end = [('H', ((0, 0), (0, 1))), ('H', ((3, 0), (3, 1))), ('R', ((0, 2),)), ('R', ((0, 3),)), ('R', ((1, 3),)),
       ('R', ((2, 1),)), ('R', ((3, 2),)), ('V', ((1, 0), (2, 0))), ('L', ((1, 2), (2, 2), (2, 3)))]
canon = lambda ps: tuple(sorted(ps))
S, E = canon(start), canon(end)

def occupied(ps): return {x for _, cs in ps for x in cs}

def neighbors(ps):
    occ = occupied(ps)
    for i, (t, cs) in enumerate(ps):
        others = occ - set(cs)
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ncs = tuple((r + dr, c + dc) for r, c in cs)
            if all(0 <= r < 4 and 0 <= c < 4 and (r, c) not in others for r, c in ncs):
                new = list(ps); new[i] = (t, ncs); yield canon(new)

def bfs(src):
    d = {src: 0}; q = deque([src])
    while q:
        s = q.popleft()
        for n in neighbors(s):
            if n not in d: d[n] = d[s] + 1; q.append(n)
    return d

dS, dE = bfs(S), bfs(E); D = dS[E]
print('optimal solution length:', D, 'moves')
layers = defaultdict(set)   # position number (1-based) -> set of blank sums over all optimal paths
for s, d in dS.items():
    if d + dE.get(s, 10**9) == D:
        o = occupied(s)
        layers[d + 1].add(sum(lab(r, c) for r in range(4) for c in range(4) if (r, c) not in o))

txt = open(B + '/src/puzzles/33.txt').read().split('Here is the ciphertext:')[1].split('As usual')[0]
nums = [int(x) for x in re.findall(r'\d+', txt)]
AL = ' ABCDEFGHIJKLMNOPQRSTUVWXYZ., '
assert all(len(layers[n]) == 1 for n in nums), 'ambiguous position used'
plain = ''.join(AL[next(iter(layers[n]))] for n in nums)
print(len(nums), 'numbers,', len(set(nums)), 'distinct')
print(plain)
open(B + '/results/33_plain.txt', 'w').write(plain + '\n')
