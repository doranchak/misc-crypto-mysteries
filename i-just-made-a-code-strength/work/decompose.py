# Decompose each thumbnail line into per-cell stroke/dot elements by NNLS on rendered templates.
import sys, json, numpy as np
sys.path.insert(0, sys.argv[1])
from model import load_thumb, render, SEGS, DOTS
from scipy.optimize import nnls
D = load_thumb(sys.argv[2])
OUT = sys.argv[3]
G = {'s': 5.4, 'w': 0.6, 'r': 0.7, 'blur': 0.35}
ELEM = list(SEGS) + [k for k in DOTS if k[1] != 'b']   # 8 strokes + 9 lattice dots
LINES_Y = [5.5, 15.4, 26.2, 36.9, 47.3, 57.7, 68.0]
NC = 20
def band(Y):
    oy = int(np.floor(Y)) - 3
    return oy, 13
def templates(cells, Y, oy, H):
    T, idx = [], []
    for k, (cx, dy) in enumerate(cells):
        for e in ELEM:
            T.append(render([(cx, Y+dy, e)], 140, H, 0, oy, G).ravel()); idx.append((k, e))
    return np.array(T).T, idx
def solve(A, b):
    A1 = np.c_[A, np.ones(len(b)), -np.ones(len(b))]
    c, r = nnls(A1, b, maxiter=5000)
    return c[:-2], r
result = {}
for li, Y in enumerate(LINES_Y):
    oy, H = band(Y)
    obs = D[oy:oy+H, :].ravel()
    cells = [[5.5 + k*6.75, 0.0] for k in range(NC)]
    # vertical refinement of the line, then per-cell jitter
    for it in range(3):
        A, idx = templates(cells, Y, oy, H)
        c, r = solve(A, obs)
        # per-cell jitter search
        for k in range(NC):
            base_other = A @ c - A[:, [i for i,(kk,e) in enumerate(idx) if kk==k]] @ c[[i for i,(kk,e) in enumerate(idx) if kk==k]]
            best = None
            for dx in np.arange(-0.75, 0.76, 0.25):
                for dy in np.arange(-0.5, 0.51, 0.25):
                    cx = 5.5 + k*6.75 + dx
                    Tk = np.array([render([(cx, Y+dy, e)], 140, H, 0, oy, G).ravel() for e in ELEM]).T
                    ck, rk = solve(Tk, obs - base_other)
                    if best is None or rk < best[0]: best = (rk, dx, dy)
            cells[k] = [5.5 + k*6.75 + best[1], best[2]]
        A, idx = templates(cells, Y, oy, H)
        c, r = solve(A, obs)
        print('line', li+1, 'iter', it, 'resid %.3f' % r, flush=True)
    line = []
    for k in range(NC):
        co = {e: round(float(c[i]), 2) for i, (kk, e) in enumerate(idx) if kk == k and c[i] > 0.15}
        line.append({'k': k, 'x': round(cells[k][0], 2), 'dy': cells[k][1], 'coef': co})
    result[li+1] = line
    for cell in line:
        print('  L%d c%02d x=%.2f dy=%+.2f ' % (li+1, cell['k'], cell['x'], cell['dy']), ' '.join(f'{e}:{v}' for e, v in sorted(cell['coef'].items(), key=lambda t: -t[1])))
json.dump(result, open(OUT, 'w'), indent=1)
