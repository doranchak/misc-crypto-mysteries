"""Step 1: locate every grid (puzzle pages img-001..018, solution pages
img-019..036), build a deformable row x column lattice of letter cells, and save
per-cell glyph crops for classification.

Output: SCRATCH/cells.pkl  (list of grid dicts)
"""
import pickle
import sys
import cv2
import numpy as np
import seg

SCRATCH = '/private/tmp/claude-501/-Users-doranchak-projects-github-misc-crypto-mysteries/34aa750d-3965-4973-a039-ad2004a51c53/scratchpad'
CANVAS = 40      # normalised glyph canvas
CAP = 26         # normalised cap height in canvas pixels


def puzzle_numbers(k):
    """image index -> list of (puzzle number, side) in left-to-right order."""
    if k in (1, 19):
        return [(1, 'right')]
    kk = k if k < 19 else k - 18
    return [(2 * kk - 2, 'left'), (2 * kk - 1, 'right')]


def fill_positions(cell, pos_of, R, K):
    """Return array (R,K,2) of centres, predicting missing ones from neighbours."""
    pos = np.full((R, K, 2), np.nan)
    for (r, c), v in cell.items():
        pos[r, c] = pos_of(v)
    for _ in range(5):
        miss = np.argwhere(np.isnan(pos[:, :, 0]))
        if len(miss) == 0:
            break
        for r, c in miss:
            preds = []
            for dr, dc in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                a = (r + dr, c + dc); b = (r + 2 * dr, c + 2 * dc)
                if 0 <= a[0] < R and 0 <= a[1] < K and 0 <= b[0] < R and 0 <= b[1] < K:
                    if not np.isnan(pos[a][0]) and not np.isnan(pos[b][0]):
                        preds.append(2 * pos[a] - pos[b])
            # also midpoints
            for dr, dc in [(0, 1), (1, 0)]:
                a = (r + dr, c + dc); b = (r - dr, c - dc)
                if 0 <= a[0] < R and 0 <= a[1] < K and 0 <= b[0] < R and 0 <= b[1] < K:
                    if not np.isnan(pos[a][0]) and not np.isnan(pos[b][0]):
                        preds.append((pos[a] + pos[b]) / 2)
            if preds:
                pos[r, c] = np.mean(preds, 0)
    return pos


def _select(norm, center, p, thr, low=None):
    """Hysteresis selection: components of (norm < low) that contain a core pixel
    (norm < thr) and sit on the cell centre."""
    if low is None:
        low = min(thr + 0.12, 0.9)
    H, W = norm.shape
    cx, cy = center
    half = int(round(0.50 * p))
    x0, x1 = int(max(0, cx - half)), int(min(W, cx + half + 1))
    y0, y1 = int(max(0, cy - half)), int(min(H, cy + half + 1))
    win_n = norm[y0:y1, x0:x1]
    win_bw = (win_n < low).astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(win_bw, 8)
    lcx, lcy = cx - x0, cy - y0
    keep = np.zeros_like(win_bw)
    r = 0.28 * p
    for i in range(1, n):
        x, y, w, h, a = stats[i]
        if a < 4:
            continue
        if x <= lcx + r and x + w >= lcx - r and y <= lcy + r and y + h >= lcy - r:
            m = lab == i
            if win_n[m].min() >= thr:
                continue
            ys, xs = np.nonzero(m)
            if np.mean((np.abs(xs - lcx) < 0.40 * p) & (np.abs(ys - lcy) < 0.40 * p)) < 0.6:
                continue
            if w > 0.8 * p or h > 0.8 * p:      # box-line remnants etc.
                continue
            keep |= m.astype(np.uint8)
    return keep, (x0, y0, x1, y1), win_n


def glyph_at(norm, bw, center, p, cap_h, recenter=False, fx=1.0, fy=1.0):
    """Extract a normalised glyph image around a cell centre.
    Returns (canvas, info, window, clean_window_uint8)."""
    used_thr = None
    for thr in (0.70, 0.78, 0.86):
        keep, win, win_n = _select(norm, center, p, thr)
        if keep.any():
            used_thr = thr
            break
    if recenter and keep.any():
        ys, xs = np.nonzero(keep)
        x0, y0 = win[0], win[1]
        bcx, bcy = x0 + (xs.min() + xs.max() + 1) / 2, y0 + (ys.min() + ys.max() + 1) / 2
        if ys.max() - ys.min() + 1 >= 0.7 * cap_h:      # full-height letter: trust its centre
            center = (bcx, bcy)
        else:
            center = (bcx, center[1])
        keep, win, win_n = _select(norm, center, p, used_thr)
    x0, y0, x1, y1 = win
    lcx, lcy = center[0] - x0, center[1] - y0
    ink = np.clip((1.0 - win_n) / 0.55, 0, 1)
    mask = cv2.dilate(keep, np.ones((3, 3), np.uint8))
    ink = ink * mask
    clean = (255 * (1 - ink)).astype(np.uint8)
    canvas = np.zeros((CANVAS, CANVAS), np.float32)
    info = dict(empty=True, thr=used_thr, center=(float(center[0]), float(center[1])))
    ys, xs = np.nonzero(keep)
    if len(ys) == 0:
        return canvas, info, win, clean
    bx0, bx1, by0, by1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    s = CAP / cap_h
    g = ink[max(0, by0 - 1):by1 + 1, max(0, bx0 - 1):bx1 + 1]
    gw, gh = max(1, int(round(g.shape[1] * s * fx))), max(1, int(round(g.shape[0] * s * fy)))
    gw, gh = min(gw, CANVAS), min(gh, CANVAS)
    g = cv2.resize(g, (gw, gh), interpolation=cv2.INTER_AREA)
    ccy = (by0 + by1) / 2
    ox = int(round(CANVAS / 2 - gw / 2))
    oy = int(round(CANVAS / 2 + (ccy - lcy) * s * fy - gh / 2))
    oy = min(max(oy, 0), CANVAS - gh)
    canvas[oy:oy + gh, ox:ox + gw] = g
    info.update(empty=False, w=int(bx1 - bx0), h=int(by1 - by0), dy=float(ccy - lcy))
    return canvas, info, win, clean


def process(k):
    f = 'img-%03d.jpg' % k
    sol = k >= 19
    im = cv2.imread(seg.WS + '/' + f)
    norm, bw, lab, comps = seg.grid_blobs(im, solutions=sol)
    if sol:
        _, lines = seg.remove_lines((norm < 0.80).astype(np.uint8))
        norm = norm.copy()
        norm[lines > 0] = 1.0
    C = [c for c in comps if seg.letter_like(c) or seg.hyphen_like(c)]
    L = [c for c in comps if seg.letter_like(c)]
    p = seg.estimate_pitch(L)
    grids = seg.find_grids(C, p)
    good = []
    for g in grids:
        cell, R, K = seg.normalise_cells(g)
        if R >= 10 and K >= 10 and len(cell) >= 0.9 * R * K:
            good.append((cell, R, K))
    good.sort(key=lambda t: min(C[v]['cx'] for v in t[0].values()))
    names = puzzle_numbers(k)
    assert len(good) == len(names), (f, len(good))
    out = []
    for (cell, R, K), (pz, side) in zip(good, names):
        pos = fill_positions(cell, lambda v: np.array([C[v]['cx'], C[v]['cy']]), R, K)
        hs = [C[v]['h'] for v in cell.values() if seg.letter_like(C[v])]
        cap_h = float(np.median(hs))
        # local pitch for crop windows
        dx = np.nanmedian(np.diff(pos[:, :, 0], axis=1))
        dy = np.nanmedian(np.diff(pos[:, :, 1], axis=0))
        pp = float(min(dx, dy))
        # local foreshortening (page curvature near the gutter): scale each glyph
        # so that its local column/row pitch matches the grid median
        lpx = np.zeros((R, K)); lpy = np.zeros((R, K))
        for r in range(R):
            for c in range(K):
                a, b = max(0, c - 1), min(K - 1, c + 1)
                lpx[r, c] = (pos[r, b, 0] - pos[r, a, 0]) / (b - a)
                a, b = max(0, r - 1), min(R - 1, r + 1)
                lpy[r, c] = (pos[b, c, 1] - pos[a, c, 1]) / (b - a)
        glyphs = np.zeros((R, K, CANVAS, CANVAS), np.float32)
        infos = {}
        wins = {}
        cleans = {}
        for r in range(R):
            for c in range(K):
                fx = float(np.clip(dx / lpx[r, c], 0.8, 1.4))
                fy = float(np.clip(dy / lpy[r, c], 0.8, 1.4))
                gimg, info, win, clean = glyph_at(norm, bw, pos[r, c], pp, cap_h,
                                                  recenter=(r, c) not in cell, fx=fx, fy=fy)
                info['blob'] = (r, c) in cell
                glyphs[r, c] = gimg
                infos[(r, c)] = info
                wins[(r, c)] = win
                cleans[(r, c)] = clean
        out.append(dict(image=f, k=k, solution=sol, puzzle=pz, side=side, R=R, K=K,
                        pos=pos, pitch=pp, cap_h=cap_h, glyphs=glyphs, infos=infos, wins=wins,
                        cleans=cleans))
        print(f, 'P%d' % pz, side, '%dx%d' % (R, K), 'missing', R * K - len(cell), 'pitch %.1f cap %.1f' % (pp, cap_h))
    return out


if __name__ == '__main__':
    allg = []
    for k in range(1, 37):
        allg += process(k)
    with open(SCRATCH + '/cells.pkl', 'wb') as fh:
        pickle.dump(allg, fh)
