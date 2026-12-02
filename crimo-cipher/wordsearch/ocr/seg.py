"""Segmentation helpers: find letter blobs in a page photo and organise them
into word-search grids (rows x columns) that tolerate page curvature."""
import cv2
import numpy as np

WS = '/Users/doranchak/projects/github/misc-crypto-mysteries/crimo-cipher/wordsearch'


def normalize(img_bgr):
    g = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    bg = cv2.dilate(g, np.ones((25, 25), np.uint8))
    bg = cv2.GaussianBlur(bg, (0, 0), 10)
    return np.clip(g / np.maximum(bg, 1), 0, 1.2)


def components(norm, thr=0.70):
    bw = (norm < thr).astype(np.uint8)
    n, lab, stats, cent = cv2.connectedComponentsWithStats(bw, 8)
    comps = []
    for i in range(1, n):
        x, y, w, h, a = stats[i]
        comps.append(dict(id=i, x=int(x), y=int(y), w=int(w), h=int(h), a=int(a),
                          cx=float(x + w / 2), cy=float(y + h / 2)))
    return comps, lab


def letter_like(c, hmin=9, hmax=40):
    """Full-height glyphs (letters)."""
    return hmin <= c['h'] <= hmax and 2 <= c['w'] <= 40 and c['a'] >= 12


def chain_rows(comps, pitch_x, pitch_y):
    """Link each blob to its right neighbour (dx ~ pitch, small dy) -> rows."""
    pts = sorted(comps, key=lambda c: c['cx'])
    right = {}
    left_taken = set()
    for i, c in enumerate(pts):
        best = None
        for d in pts[i + 1:]:
            dx = d['cx'] - c['cx']
            if dx > 1.7 * pitch_x:
                break
            if dx < 0.45 * pitch_x:
                continue
            dy = abs(d['cy'] - c['cy'])
            if dy > 0.4 * pitch_y:
                continue
            score = abs(dx - pitch_x) + 2 * dy
            if best is None or score < best[0]:
                best = (score, d)
        if best is not None:
            right[id(c)] = best[1]
    has_left = set(id(v) for v in right.values())
    rows = []
    for c in pts:
        if id(c) in has_left:
            continue
        r = [c]
        while id(r[-1]) in right:
            r.append(right[id(r[-1])])
        rows.append(r)
    return rows


def remove_lines(bw, minlen=26):
    """Remove long horizontal / vertical strokes (solution boxes, rules)."""
    h = cv2.morphologyEx(bw, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (minlen, 1)))
    v = cv2.morphologyEx(bw, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, minlen)))
    lines = cv2.dilate(h | v, np.ones((3, 3), np.uint8))
    return bw & (1 - lines), lines


def grid_blobs(img_bgr, thr=0.70, solutions=False):
    norm = normalize(img_bgr)
    bw = (norm < thr).astype(np.uint8)
    if solutions:
        bw, _ = remove_lines(bw)
    n, lab, stats, cent = cv2.connectedComponentsWithStats(bw, 8)
    comps = []
    for i in range(1, n):
        x, y, w, h, a = stats[i]
        comps.append(dict(id=i, x=int(x), y=int(y), w=int(w), h=int(h), a=int(a),
                          cx=float(x + w / 2), cy=float(y + h / 2)))
    return norm, bw, lab, comps


def estimate_pitch(L):
    P = np.array([[c['cx'], c['cy']] for c in L])
    dxs = []
    for i in range(len(P)):
        d = P - P[i]
        m = (np.abs(d[:, 1]) < 8) & (d[:, 0] > 22) & (d[:, 0] < 60)
        if m.any():
            dxs.append(d[m, 0].min())
    hist, edges = np.histogram(dxs, bins=np.arange(22, 61, 1))
    k = np.argmax(hist)
    sel = [d for d in dxs if edges[k] - 2 <= d <= edges[k] + 3]
    return float(np.median(sel))


def hyphen_like(c):
    return 2 <= c['h'] <= 7 and 5 <= c['w'] <= 16 and c['a'] >= 8


def grid_candidates(comps, p):
    C = [c for c in comps if letter_like(c) or hyphen_like(c)]
    P = np.array([[c['cx'], c['cy']] for c in C])
    out = []
    for i, c in enumerate(C):
        d = P - P[i]
        same = np.abs(d[:, 1]) < 0.3 * p
        adx = np.abs(d[:, 0])
        close = same & (adx > 0.5) & (adx < 0.55 * p)
        nb = same & (adx > 0.7 * p) & (adx < 1.4 * p)
        vert = (np.abs(d[:, 0]) < 0.4 * p) & (np.abs(d[:, 1]) > 0.7 * p) & (np.abs(d[:, 1]) < 1.4 * p)
        if not close.any() and nb.any() and vert.any():
            out.append(c)
    return out


def split_pages(G, p):
    xs = sorted(c['cx'] for c in G)
    gaps = [(xs[i + 1] - xs[i], i) for i in range(len(xs) - 1)]
    big = [g for g in gaps if g[0] > 2.2 * p]
    if not big:
        return [G]
    g, i = max(big)
    cut = (xs[i] + xs[i + 1]) / 2
    return [[c for c in G if c['cx'] < cut], [c for c in G if c['cx'] >= cut]]


def grow_lattice(C, seed_idx, p, tol=0.32):
    """Grow a deformable lattice from a seed blob.  Returns dict (r,c)->blob index."""
    P = np.array([[c['cx'], c['cy']] for c in C])
    used = {seed_idx}
    cell = {(0, 0): seed_idx}
    pos = {(0, 0): P[seed_idx]}
    frontier = [(0, 0)]
    steps = [(0, 1), (0, -1), (1, 0), (-1, 0)]
    while frontier:
        new = []
        for (r, c) in frontier:
            for dr, dc in steps:
                rc = (r + dr, c + dc)
                if rc in cell:
                    continue
                # local step vector: from an assigned pair in the same direction nearby
                vec = None
                for k in range(1, 4):
                    a, b = (r - k * dr, c - k * dc), (r - (k - 1) * dr, c - (k - 1) * dc)
                    if a in pos and b in pos:
                        vec = pos[b] - pos[a]
                        break
                if vec is None:
                    # look at neighbouring rows/cols for same-direction step
                    for off in [(1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2)]:
                        a = (r + off[0], c + off[1]); b = (a[0] + dr, a[1] + dc)
                        if a in pos and b in pos:
                            vec = pos[b] - pos[a]
                            break
                if vec is None:
                    vec = np.array([dc * p, dr * p], float)
                pred = pos[(r, c)] + vec
                d = np.hypot(*(P - pred).T)
                order = np.argsort(d)
                for j in order[:3]:
                    if d[j] > tol * p:
                        break
                    if j not in used:
                        used.add(j)
                        cell[rc] = j
                        pos[rc] = P[j]
                        new.append(rc)
                        break
        frontier = new
    return cell, pos


def find_grids(C, p, min_cells=100):
    remaining = set(range(len(C)))
    P = np.array([[c['cx'], c['cy']] for c in C])
    grids = []
    # seed score: number of lattice neighbours
    def score(i):
        d = P - P[i]
        s = 0
        for v in [(p, 0), (-p, 0), (0, p), (0, -p)]:
            s += np.any(np.hypot(d[:, 0] - v[0], d[:, 1] - v[1]) < 0.25 * p)
        return s
    order = sorted(range(len(C)), key=lambda i: -score(i))
    for i in order:
        if i not in remaining or score(i) < 4:
            continue
        sub = sorted(remaining)
        idx = {g: k for k, g in enumerate(sub)}
        cell, pos = grow_lattice([C[g] for g in sub], idx[i], p)
        if len(cell) < min_cells:
            remaining.discard(i)
            continue
        cell = {rc: sub[k] for rc, k in cell.items()}
        for g in cell.values():
            remaining.discard(g)
        grids.append(cell)
    return grids


def normalise_cells(cell):
    rs = [r for r, c in cell]; cs = [c for r, c in cell]
    r0, c0 = min(rs), min(cs)
    return {(r - r0, c - c0): v for (r, c), v in cell.items()}, max(rs) - r0 + 1, max(cs) - c0 + 1
