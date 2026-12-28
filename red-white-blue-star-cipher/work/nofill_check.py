"""Is the fill rule ("all grey stars are counted once") an extra rule or forced?
Drop it (grey cells may have degree 0 or 2) and ask z3 for a routing that leaves grey cells unused.
Edges = 42 + (grey cells used), and every path's length has the parity of its Manhattan distance
(sum 300, even), so <= 356 edges means at least 2 of the 316 grey cells are skipped.
Usage: python3.11 -I nofill_check.py <image.png> <n>"""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from z3 import If, Sum
from stars import pairs
from flow_solve import solve
n = int(sys.argv[2]) if len(sys.argv) > 2 else 20
prs, _ = pairs(sys.argv[1], n)
K = len(prs); full = K + n*n - 2*K
print('pairs', len(prs), 'sum of Manhattan distances', sum(abs(a[0]-b[0]) + abs(a[1]-b[1]) for a, b in prs))
for b in (full, full - 2):
    s, E, col, term, cells = solve(prs, n, fill=False)
    s.add(Sum([If(e, 1, 0) for e in E.values()]) <= b)
    print(f'no fill rule, at most {b} edges ({b-K} of {n*n-2*K} grey cells used):', s.check())
