"""Read the answer boxes on the Solutions pages: for every cell measure box-line
ink on its four sides; horizontal-word cells have top+bottom lines, vertical-word
cells have left+right lines.  Compare with the placements found by search."""
import pickle
import cv2
import numpy as np
import seg
from extract import SCRATCH
from validate import load_lists, find

G = {(g['k'], g['puzzle']): g for g in pickle.load(open(SCRATCH + '/cells.pkl', 'rb'))}
F = pickle.load(open(SCRATCH + '/final_grids.pkl', 'rb'))
L = load_lists()


def side_ink(lines, pos, r, c, R, K):
    cx, cy = pos[r, c]
    # half-distances to neighbours
    def mid(a, b):
        return (a + b) / 2
    up = mid(pos[r, c, 1], pos[r - 1, c, 1]) if r > 0 else cy - (pos[r + 1, c, 1] - cy) / 2
    dn = mid(pos[r, c, 1], pos[r + 1, c, 1]) if r < R - 1 else cy + (cy - pos[r - 1, c, 1]) / 2
    lf = mid(pos[r, c, 0], pos[r, c - 1, 0]) if c > 0 else cx - (pos[r, c + 1, 0] - cx) / 2
    rt = mid(pos[r, c, 0], pos[r, c + 1, 0]) if c < K - 1 else cx + (cx - pos[r, c - 1, 0]) / 2
    hw = (rt - lf) * 0.3; hh = (dn - up) * 0.3
    tol = 0.22 * (rt - lf)
    def frac(ya, yb, xa, xb, axis):
        sub = lines[int(ya):int(yb) + 1, int(xa):int(xb) + 1]
        if sub.size == 0:
            return 0
        return sub.any(axis=axis).mean()
    top = frac(up - tol, up + tol, cx - hw, cx + hw, 0)
    bot = frac(dn - tol, dn + tol, cx - hw, cx + hw, 0)
    left = frac(cy - hh, cy + hh, lf - tol, lf + tol, 1)
    right = frac(cy - hh, cy + hh, rt - tol, rt + tol, 1)
    return top, bot, left, right


def main():
    out = {}
    tot_bad = 0
    for pz in sorted(F):
        kB = (1 if pz == 1 else pz // 2 + 1) + 18
        g = G[(kB, pz)]
        im = cv2.imread(seg.WS + '/' + g['image'])
        norm = seg.normalize(im)
        _, lines = seg.remove_lines((norm < 0.80).astype(np.uint8), minlen=22)
        R, K = g['R'], g['K']
        H = np.zeros((R, K), bool); V = np.zeros((R, K), bool)
        for r in range(R):
            for c in range(K):
                t, b, l, rr = side_ink(lines, g['pos'], r, c, R, K)
                H[r, c] = t > 0.6 and b > 0.6
                V[r, c] = l > 0.6 and rr > 0.6
        # check every placement option: full box = side lines along the word
        # plus end caps (vertical caps for E/W words, horizontal caps for N/S)
        S = {}
        for r in range(R):
            for c in range(K):
                S[(r, c)] = side_ink(lines, g['pos'], r, c, R, K)
        rows = F[pz]
        chosen = {}
        bad = []
        for w in L[pz]['A']:
            ex, _ = find(rows, w)
            if not ex:
                ex, _ = find(rows, w.replace('-', ''))
            scored = []
            for start, cells in ex:
                d = start[2]
                cs = sorted(cells)
                if d in ('E', 'W'):
                    sides = [min(S[x][0], S[x][1]) for x in cs]
                    caps = [S[cs[0]][2], S[cs[-1]][3]]
                elif d in ('S', 'N'):
                    sides = [min(S[x][2], S[x][3]) for x in cs]
                    caps = [S[cs[0]][0], S[cs[-1]][1]]
                else:
                    sides, caps = [0], [0]
                s = min(min(sides), min(caps))
                scored.append((s, start, cells))
            scored.sort(key=lambda t: -t[0])
            chosen[w] = scored[0]
            if scored[0][0] < 0.5:
                bad.append((w, round(float(scored[0][0]), 2), scored[0][1]))
            if len(scored) > 1 and scored[1][0] >= 0.5:
                bad.append((w, 'AMBIGUOUS', [(s[1], round(float(s[0]), 2)) for s in scored]))
        # boxed cells not explained by any chosen placement
        cov = set()
        for s, start, cells in chosen.values():
            cov |= set(cells)
        unexpl = [(r, c) for r in range(R) for c in range(K) if (H[r, c] or V[r, c]) and (r, c) not in cov]
        out[pz] = {w: (v[1], v[0]) for w, v in chosen.items()}
        tot_bad += len(bad)
        print('P%d words boxed=%d/%d issues=%s' % (pz, sum(1 for v in chosen.values() if v[0] >= 0.5), len(chosen), bad))
    pickle.dump(out, open(SCRATCH + '/box_placements.pkl', 'wb'))
    print('words not confirmed by boxes:', tot_bad)


if __name__ == '__main__':
    main()
