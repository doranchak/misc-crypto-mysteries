import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
G = ROWS['3']; R = 22; C = 24
def path_even(c):
    out = []
    for k in range(11): out += [(2 * k, c), (20 - 2 * k, 23 - c)]
    return out
def path_odd(c):
    out = []
    for k in range(11): out += [(21 - 2 * k, 23 - c), (1 + 2 * k, c)]
    return out
seq = [('E', 0, 'F'), ('O', 1, 'R'), ('E', 2, 'F'), ('O', 3, 'R'), ('E', 4, 'F'), ('O', 5, 'R'), ('E', 6, 'F'), ('O', 7, 'R'), ('E', 8, 'F'), ('O', 9, 'R'), ('E', 10, 'F'), ('O', 11, 'R'),
       ('E', 11, 'R'), ('O', 10, 'F'), ('E', 9, 'R'), ('O', 8, 'F'), ('E', 7, 'R'), ('O', 6, 'F'), ('E', 5, 'R'), ('O', 4, 'F'), ('E', 3, 'R'), ('O', 2, 'F'), ('E', 1, 'R'), ('O', 0, 'F')]
cells = []
for par, c, d in seq:
    p = path_even(c) if par == 'E' else path_odd(c)
    if d == 'R': p = p[::-1]
    cells += p
text = ''.join(G[r][c] for r, c in cells)
print(caesar(text, 12))
print(len(set(cells)), score(caesar(text, 12)))
# where does plaintext index t land in G3 (row-major index)?
pos = [r * C + c for r, c in cells]
# show K grid: K[row][col] = G3 position, with K col j = segment j (text order top->bottom)
for t in range(22):
    print(' '.join('%3d' % pos[j * 22 + t] for j in range(24)))
