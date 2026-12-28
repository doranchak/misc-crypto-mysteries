"""The first-posted image had four pixel-identical stars: the pair r3c17/r7c14 plus the two stars at r19c11
and r19c17 (OP: "the two K's at the bottom should be different"; corrected image changes only those 2 cells).
Try each of the 3 ways of pairing the four and report whether the Numberlink puzzle is solvable / unique.
Usage: python3.11 -I check_original.py <original.png> <corrected.png>"""
import sys, time
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import numpy as np, z3
from stars import load, star_cells, pairs
from flow_solve import run, unique_check
z3.set_param('timeout', 300000)
o = star_cells(load(sys.argv[1]), 20); c = star_cells(load(sys.argv[2]), 20)
changed = [k for k in sorted(o) if not np.array_equal(o[k], c[k])]
quad = sorted(k for k in o if np.array_equal(o[k], o[changed[0]]))
print('cells changed by the correction:', changed)
print('four identical stars in the original:', quad)
prs, _ = pairs(sys.argv[2], 20)
base = [p for p in prs if p[0] not in quad and p[1] not in quad]
a, b, cc, d = quad
for opt in ([(a, b), (cc, d)], [(a, cc), (b, d)], [(a, d), (b, cc)]):
    t = time.time()
    P = sorted(base + opt)
    try:
        paths, on = run(P, 20)
    except Exception as e:
        print(opt, 'solver gave up:', e); continue
    if paths is None:
        print(opt, 'no solution (UNSAT or timeout)', f'{time.time()-t:.0f}s'); continue
    u = unique_check(P, 20, on)
    print(opt, 'solvable,', 'unique' if u is True else 'NOT unique', f'{time.time()-t:.0f}s',
          'counts', [len(p)-2 for p in paths])
