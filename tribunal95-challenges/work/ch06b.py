import sys; sys.path.insert(0, sys.argv[1])
from common import qscore
s = 'uovyan-oasflditleaedeavenet.hiroshsttfbhogmfssefcpiaoiirvoaperempdiaseuwgnexenfhedsonoherad'
N = 13
# build triangle cells (r, c) with 0<=c<=r<N  (row r has r+1 cells)
cells = [(r, c) for r in range(N) for c in range(r+1)]
orders = {
 'rows': sorted(cells),
 'cols': sorted(cells, key=lambda x: (x[1], x[0])),
 'diag_rminusc': sorted(cells, key=lambda x: (x[0]-x[1], x[0])),
 'diag_rminusc_rev': sorted(cells, key=lambda x: (x[0]-x[1], -x[0])),
 'cols_rev': sorted(cells, key=lambda x: (x[1], -x[0])),
 'rows_rev': sorted(cells, key=lambda x: (x[0], -x[1])),
 'antidiag': sorted(cells, key=lambda x: (x[0]+x[1], x[0])),
 'antidiag2': sorted(cells, key=lambda x: (x[0]+x[1], -x[0])),
}
# also inverted triangle (row lengths N..1)
cells2 = [(r, c) for r in range(N) for c in range(N-r)]
orders2 = {
 'inv_rows': sorted(cells2), 'inv_cols': sorted(cells2, key=lambda x: (x[1], x[0])),
 'inv_diag': sorted(cells2, key=lambda x: (x[0]+x[1], x[0])), 'inv_diag2': sorted(cells2, key=lambda x: (x[0]+x[1], -x[0])),
 'inv_cols_rev': sorted(cells2, key=lambda x: (x[1], -x[0])),
}
res = []
allo = list(orders.items()) + list(orders2.items())
for na, wo in allo:
    for nb, ro in allo:
        if set(wo) != set(ro) or na == nb: continue
        grid = {p: ch for p, ch in zip(wo, s)}
        out = ''.join(grid[p] for p in ro)
        res.append((qscore(out), na, nb, out))
res.sort(reverse=True)
for x in res[:6]: print(round(x[0], 3), x[1], x[2], x[3])
