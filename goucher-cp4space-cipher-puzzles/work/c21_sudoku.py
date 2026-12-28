"""Cipher 21: letter/digit Sudoku. Solve the Sudoku from the digit givens (count solutions)."""
import sys, os
G = ["TNV42YYRJ", "EWUJBH61P", "3R8JXHH5N", "9L5K31W6O", "GU7JCQJLX", "I24GMC9YW", "VYHXN6ESI", "ANMXJ5VRK", "BJ2PP4XJ7"]
open(os.path.dirname(os.path.abspath(__file__))+'/../src/ct/21.txt', 'w').write('\n'.join(G)+'\n')
grid = [[int(c) if c.isdigit() else 0 for c in r] for r in G]
sols = []
def ok(g, r, c, v):
    if v in g[r]: return False
    if any(g[i][c] == v for i in range(9)): return False
    br, bc = 3*(r//3), 3*(c//3)
    return all(g[i][j] != v for i in range(br, br+3) for j in range(bc, bc+3))
def solve(g):
    for r in range(9):
        for c in range(9):
            if g[r][c] == 0:
                for v in range(1, 10):
                    if ok(g, r, c, v):
                        g[r][c] = v; solve(g); g[r][c] = 0
                        if len(sols) > 5: return
                return
    sols.append([row[:] for row in g])
solve(grid)
print(len(sols), 'solutions')
for s in sols[:2]:
    print('\n'.join(''.join(map(str, r)) for r in s)); print()
S = sols[0]
import collections
for name, D in (('numpad', {8: (-1, 0), 2: (1, 0), 4: (0, -1), 6: (0, 1), 7: (-1, -1), 9: (-1, 1), 1: (1, -1), 3: (1, 1)}),
                ('phone', {2: (-1, 0), 8: (1, 0), 4: (0, -1), 6: (0, 1), 1: (-1, -1), 3: (-1, 1), 7: (1, -1), 9: (1, 1)})):
    nxt = {}; bad = 0
    for r in range(9):
        for c in range(9):
            d = D.get(S[r][c])
            if d is None: continue
            rr, cc = r+d[0], c+d[1]
            if 0 <= rr < 9 and 0 <= cc < 9: nxt[(r, c)] = (rr, cc)
            else: bad += 1
    indeg = collections.Counter(nxt.values())
    print(name, 'off-board', bad, 'max indeg', max(indeg.values()), 'sources', sum(1 for r in range(9) for c in range(9) if (r, c) not in indeg))
B = os.path.dirname(os.path.abspath(__file__)) + "/.."
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from lib import qscore
cells = [(r, c) for r in range(9) for c in range(9) if not G[r][c].isdigit()]
orders = {'row': cells, 'col': sorted(cells, key=lambda x: (x[1], x[0])),
          'digit_row': sorted(cells, key=lambda x: (S[x[0]][x[1]], x[0], x[1])), 'digit_col': sorted(cells, key=lambda x: (S[x[0]][x[1]], x[1], x[0])),
          'box': sorted(cells, key=lambda x: (x[0]//3*3+x[1]//3, x[0], x[1]))}
for oname, od in orders.items():
    for sh in (0, 1, -1):
        s = ''.join(chr((ord(G[r][c])-65 + sh*S[r][c]) % 26 + 65) for r, c in od)
        print(oname, sh, round(qscore(s), 2), s[:60])
SH = [''.join('.' if G[r][c].isdigit() else chr((ord(G[r][c])-65 - S[r][c]) % 26 + 65) for c in range(9)) for r in range(9)]
print('\n'.join(SH))
from lib import Q, idx, qscore_arr
import numpy as np
L = {(r, c): SH[r][c] for r in range(9) for c in range(9) if SH[r][c] != '.'}
def nb(p): r, c = p; return [q for q in ((r-1, c), (r+1, c), (r, c-1), (r, c+1)) if q in L]
beam = [([s], L[s]) for s in L]
for step in range(len(L)-1):
    new = []
    for path, txt in beam:
        for q in nb(path[-1]):
            if q not in path: new.append((path+[q], txt+L[q]))
    new.sort(key=lambda x: -qscore_arr(idx(x[1])))
    beam = new[:4000]
    if not beam: break
best = beam[0]; print(len(best[0]), best[1]); open(B+'/results/21_plain.txt', 'w').write(best[1]+'\n')
