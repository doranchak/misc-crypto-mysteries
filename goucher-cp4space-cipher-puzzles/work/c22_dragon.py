"""Cipher 22: letters on a 13x18 grid (dragon-curve layout), shaded light->dark green.
Transcription below (row by row, '.' = empty cell); order the letters by their shade."""
import sys, os, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from lib import qscore
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
im = np.array(Image.open(B+'/src/cp4space/img/22_dragon-cipher.png').convert('RGB')).astype(int)
rows = [(5, 21), (39, 55), (73, 89), (107, 123), (142, 158), (176, 192), (210, 226), (244, 260), (279, 295), (313, 329), (347, 367), (381, 397), (416, 432), (450, 466), (484, 500), (518, 534), (553, 569), (587, 603)]
cols = [(0, 17), (34, 52), (68, 86), (100, 123), (137, 155), (168, 191), (205, 223), (240, 257), (271, 294), (308, 326), (343, 360), (377, 394), (411, 428)]
occ = []; cells = {}
for i, (y0, y1) in enumerate(rows):
    line = ''
    for j, (x0, x1) in enumerate(cols):
        p = im[y0:y1, x0:x1].reshape(-1, 3); ink = p[p.sum(1) < 600]
        if len(ink) > 8:
            cells[(i, j)] = ink.mean(0); line += '#'
        else: line += '.'
    occ.append(line)
print('\n'.join(occ))
T = ["..OM..ED.....", "...FR..IN....", "ERNADECO.....", ".NVBIONBY....", "NG..RMYV..1..", ".TI..TESW..I-",
     "....SWNSTOEP.", ".....ASERRYTH", "..PHDIETSE...", "...CIORURBA..", "SI,WISNS.....", ".POERTHRA....",
     "ON..APPO..EA.", ".TI..ISTA..ES", "....ACTICHCH.", ".....ARSIHICH", "....RA..AC...", ".....TE..PL.."]
T[4] = T[4][:11] + '.' + T[4][12:]  # the full stop after '1' (too small for the ink detector)
open(B+'/src/ct/22.txt', 'w').write('\n'.join(T).replace('.', ' ') + '\n(full stop at row 5 col 12 after the 1)\n')
items = []
for i, line in enumerate(T):
    for j, ch in enumerate(line):
        if (i, j) in cells or (i, j) == (4, 11):
            col = cells.get((i, j))
            if col is None:
                y0, y1 = rows[i]; x0, x1 = cols[j]; p = im[y0:y1, x0:x1].reshape(-1, 3); col = p[p.sum(1) < 700].mean(0)
            items.append((col, ch if ch != '.' or (i, j) == (4, 11) else '?', i, j))
missing = [(i, j) for (i, j) in cells if T[i][j] == '.']
print('cells w/o letter:', missing)
for key in (lambda x: x[0][1], lambda x: -x[0][1], lambda x: x[0].sum(), lambda x: x[0][0]):
    s = ''.join(x[1] for x in sorted(items, key=key)); print(s)
import collections
g = [round(x[0][1]) for x in items]; print(len(items), 'distinct greens', len(set(g)))
print(sorted(collections.Counter(g).items(), reverse=True)[:12])
def core(i, j):
    y0, y1 = rows[i]; x0, x1 = cols[j]; p = im[y0:y1, x0:x1].reshape(-1, 3)
    sat = p[:, 1] - (p[:, 0] + p[:, 2])/2
    k = np.argsort(-sat)[:6]; return p[k].mean(0)
items2 = [(core(i, j), ch, i, j) for (_, ch, i, j) in items]
print(sorted(set(tuple(int(v) for v in x[0]) for x in items2))[:12])
s = ''.join(x[1] for x in sorted(items2, key=lambda x: -x[0][1])); print(s)
s = ''.join(x[1] for x in sorted(items2, key=lambda x: x[0][0]+x[0][2]-x[0][1])); print(s)
# exact order: position of character n = binary digits of n read in base (i-1)
pts = []
for n in range(128):
    z = 0; b = complex(-1, 1); k = 0; m = n
    while m: 
        if m & 1: z += b**k
        m >>= 1; k += 1
    pts.append((round(z.real), round(z.imag)))
occset = {(i, j) for (_, _, i, j) in items2}
found = None
for sx in (1, -1):
    for sy in (1, -1):
        for swap in (0, 1):
            P = [((y if not swap else x)*sy, (x if not swap else y)*sx) for x, y in pts]  # (row, col)
            r0 = min(p[0] for p in P); c0 = min(p[1] for p in P)
            P2 = [(r-r0, c-c0) for r, c in P]
            if set(P2) == occset: found = P2
if found:
    grid = {(i, j): ch for (_, ch, i, j) in items2}
    s = ''.join(grid[p] for p in found); print('exact:', s)
    open(B+'/results/22_plain.txt', 'w').write(s+'\n')
else: print('no exact match')
