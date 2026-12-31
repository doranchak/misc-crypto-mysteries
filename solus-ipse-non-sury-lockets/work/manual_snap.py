"""Snap manually marked hole centres (grouped by visual row) to lattice columns and decode.
Model: x = x0 + p*c + s*r + q*c*r (perspective-ish), fitted iteratively; parity (c+r) even."""
import sys, json, numpy as np
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from dotcode_decode import decode_grid
def assign(x, r, x0, p, s, q):
    c = (x - x0 - s*r) / (p + q*r)
    lo = int(np.floor(c)); cands = [cc for cc in (lo-1, lo, lo+1, lo+2) if (cc + r) % 2 == 0]
    cc = min(cands, key=lambda t: abs(t - c))
    return cc, c
def snap(rows, W=21, p0=51.5, verbose=True):
    allx = [x for xs in rows for x in xs]
    x0, p, s, q = min(allx), p0, 0.0, 0.0
    for it in range(10):
        A, B = [], []
        for r, xs in enumerate(rows):
            for x in xs:
                cc, c = assign(x, r, x0, p, s, q)
                A.append([1, cc, r, cc*r]); B.append(x)
        x0, p, s, q = np.linalg.lstsq(np.array(A, float), np.array(B, float), rcond=None)[0]
    H = len(rows); grid = [[0]*W for _ in range(H)]; worst = []
    for r, xs in enumerate(rows):
        for x in xs:
            cc, c = assign(x, r, x0, p, s, q)
            worst.append((round(abs(cc - c), 2), r, x, cc))
            if 0 <= cc < W: grid[r][cc] = 1
            else: print('  out of range', r, x, cc)
    worst.sort(reverse=True)
    if verbose: print('fit x0=%.1f p=%.2f s=%.2f q=%.3f; worst residuals' % (x0, p, s, q), worst[:5])
    return grid
if __name__ == '__main__':
    rows = json.load(open(sys.argv[1]))
    W = rows.get('W', 21)
    grid = snap(rows['rows'], W=W, p0=rows.get('p0', 51.5))
    if rows.get('reverse_cols'): grid = [g[::-1] for g in grid]
    for r in grid: print(''.join('#' if v else '.' for v in r))
    res = decode_grid(grid)
    print('holes', sum(map(sum, grid)))
    print('DECODE', repr(res['text']), res['status'], 'mask', res['mask'], 'bad', res['bad_patterns'], 'data', res['data'])
    json.dump(grid, open(sys.argv[1].replace('.json', '_grid.json'), 'w'))
