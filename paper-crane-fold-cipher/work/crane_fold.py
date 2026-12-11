"""Flat-fold a crease pattern (SVG lines: black=border, red=M, blue=V, gray=flat)
and solve the layer order with z3, then save the folded state.

Own implementation (does not execute any third-party code); the crane crease
pattern itself is data from Jason Ku's Flat-Folder examples (MIT licence).

usage: python3.11 -I crane_fold.py <cp.svg> <out.json> ["a>b" ...]   (optional layer preferences)
"""
import sys, re, json, math, itertools
import numpy as np
from matplotlib.path import Path
import z3

EPS = 1e-7


def parse_svg(fn):
    s = open(fn).read()
    out = []
    for m in re.finditer(r'<line style="([^"]*)" x1="([^"]+)" y1="([^"]+)" x2="([^"]+)" y2="([^"]+)"', s):
        st = m.group(1)
        a = 'B' if 'black' in st else 'M' if 'red' in st else 'V' if 'blue' in st else 'F'
        x1, y1, x2, y2 = (float(v) / 1000.0 for v in m.group(2, 3, 4, 5))
        out.append(((x1, y1), (x2, y2), a))
    return out


def seg_inter(p, q, r, s):
    """return parameters (t,u) of intersection of p+t(q-p) and r+u(s-r), or None"""
    d1 = (q[0] - p[0], q[1] - p[1]); d2 = (s[0] - r[0], s[1] - r[1])
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(den) < 1e-12:
        return None
    w = (r[0] - p[0], r[1] - p[1])
    t = (w[0] * d2[1] - w[1] * d2[0]) / den
    u = (w[0] * d1[1] - w[1] * d1[0]) / den
    if -1e-9 <= t <= 1 + 1e-9 and -1e-9 <= u <= 1 + 1e-9:
        return t, u
    return None


def build_cp(lines):
    lines = [l for l in lines if l[2] != 'F']
    verts = []
    def vid(p):
        for i, v in enumerate(verts):
            if abs(v[0] - p[0]) < 1e-6 and abs(v[1] - p[1]) < 1e-6:
                return i
        verts.append(p)
        return len(verts) - 1
    params = [[0.0, 1.0] for _ in lines]
    for i, j in itertools.combinations(range(len(lines)), 2):
        r = seg_inter(lines[i][0], lines[i][1], lines[j][0], lines[j][1])
        if r:
            params[i].append(r[0]); params[j].append(r[1])
    # also endpoints lying on other segments (T-junction, collinear handled by param add)
    for i, (p, q, a) in enumerate(lines):
        for j, (r, s, b) in enumerate(lines):
            if i == j:
                continue
            for e in (r, s):
                d = (q[0] - p[0], q[1] - p[1]); L2 = d[0] ** 2 + d[1] ** 2
                t = ((e[0] - p[0]) * d[0] + (e[1] - p[1]) * d[1]) / L2
                if 0 < t < 1:
                    px = (p[0] + t * d[0], p[1] + t * d[1])
                    if math.hypot(px[0] - e[0], px[1] - e[1]) < 1e-6:
                        params[i].append(t)
    edges = {}
    for i, (p, q, a) in enumerate(lines):
        ts = sorted(set(round(t, 9) for t in params[i]))
        pts = [vid((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1]))) for t in ts]
        for u, v in zip(pts, pts[1:]):
            if u != v:
                edges[frozenset((u, v))] = a
    # half-edge face tracing
    nb = {i: [] for i in range(len(verts))}
    for e in edges:
        u, v = tuple(e)
        nb[u].append(v); nb[v].append(u)
    ang = lambda u, v: math.atan2(verts[v][1] - verts[u][1], verts[v][0] - verts[u][0])
    for u in nb:
        nb[u].sort(key=lambda v: ang(u, v))
    used = set(); faces = []
    for e in edges:
        for (u, v) in (tuple(e), tuple(e)[::-1]):
            if (u, v) in used:
                continue
            cyc = []; a, b = u, v
            while (a, b) not in used:
                used.add((a, b)); cyc.append(a)
                lst = nb[b]; k = lst.index(a)
                c = lst[(k - 1) % len(lst)]
                a, b = b, c
            faces.append(cyc)
    def area(c):
        return 0.5 * sum(verts[c[i]][0] * verts[c[(i + 1) % len(c)]][1] - verts[c[(i + 1) % len(c)]][0] * verts[c[i]][1] for i in range(len(c)))
    faces = [f for f in faces if area(f) > 1e-9]
    return verts, edges, faces


def refl_matrix(p, q):
    """affine 3x3 reflection about line pq"""
    dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy); dx /= L; dy /= L
    R = np.array([[dx * dx - dy * dy, 2 * dx * dy], [2 * dx * dy, dy * dy - dx * dx]])
    t = np.array(p) - R @ np.array(p)
    A = np.eye(3); A[:2, :2] = R; A[:2, 2] = t
    return A


def main():
    lines = parse_svg(sys.argv[1])
    verts, edges, faces = build_cp(lines)
    print('vertices', len(verts), 'edges', len(edges), 'faces', len(faces))
    # face adjacency
    fe = {}
    for fi, f in enumerate(faces):
        for i in range(len(f)):
            e = frozenset((f[i], f[(i + 1) % len(f)]))
            fe.setdefault(e, []).append(fi)
    T = [None] * len(faces); flip = [None] * len(faces)
    T[0] = np.eye(3); flip[0] = False
    stack = [0]
    adj = []  # (a, b, edge, assignment)
    for e, fs in fe.items():
        if len(fs) == 2:
            adj.append((fs[0], fs[1], e, edges[e]))
    nbrs = {i: [] for i in range(len(faces))}
    for a, b, e, asg in adj:
        nbrs[a].append((b, e)); nbrs[b].append((a, e))
    while stack:
        a = stack.pop()
        for b, e in nbrs[a]:
            if T[b] is None:
                u, v = tuple(e)
                T[b] = T[a] @ refl_matrix(verts[u], verts[v])
                flip[b] = not flip[a]
                stack.append(b)
    # consistency check
    bad = 0
    for a, b, e, asg in adj:
        for u in e:
            pa = T[a] @ np.array([*verts[u], 1]); pb = T[b] @ np.array([*verts[u], 1])
            if np.linalg.norm(pa - pb) > 1e-6:
                bad += 1
    print('inconsistent crease endpoints', bad)
    F = len(faces)
    fpoly = [np.array([(T[fi] @ np.array([*verts[v], 1]))[:2] for v in f]) for fi, f in enumerate(faces)]
    paths = [Path(p) for p in fpoly]
    allp = np.vstack(fpoly); lo = allp.min(0); hi = allp.max(0)
    print('folded bbox', lo.round(4), hi.round(4))
    # cells by dense sampling with exact point-in-polygon, shrink tolerance
    N = 700
    xs = np.linspace(lo[0], hi[0], N); ys = np.linspace(lo[1], hi[1], N)
    G = np.stack(np.meshgrid(xs, ys), -1).reshape(-1, 2)
    inside = np.zeros((F, len(G)), bool)
    for fi in range(F):
        a = paths[fi].contains_points(G, radius=1e-4)
        b = paths[fi].contains_points(G, radius=-1e-4)
        inside[fi] = a & b  # strictly inside, either orientation
    keys = {}
    for k in range(len(G)):
        s = tuple(np.nonzero(inside[:, k])[0])
        if len(s) > 1:
            keys[s] = keys.get(s, 0) + 1
    cells = [s for s in keys]
    print('distinct multi-face cells', len(cells), 'max depth', max(len(s) for s in cells))
    pairs = set()
    for s in cells:
        for i, j in itertools.combinations(s, 2):
            pairs.add((i, j))
    X = {}
    def above(i, j):
        if i < j:
            if (i, j) not in X:
                X[(i, j)] = z3.Bool(f'x_{i}_{j}')
            return X[(i, j)]
        return z3.Not(above(j, i))
    S = z3.Solver()
    # crease adjacency
    for a, b, e, asg in adj:
        if asg not in 'MV':
            continue
        val = (asg == 'V') != flip[a]   # b above a ?
        S.add(above(b, a) == val)
    # taco constraints by sampling along each crease
    ntt = ntk = 0
    seen = set()
    for a, b, e, asg in adj:
        if asg not in 'MV':
            continue
        u, v = tuple(e)
        P0 = (T[a] @ np.array([*verts[u], 1]))[:2]; P1 = (T[a] @ np.array([*verts[v], 1]))[:2]
        # side of face a: interior point of a near the edge
        mid = (np.array(verts[u]) + np.array(verts[v])) / 2
        d = np.array(verts[v]) - np.array(verts[u]); n = np.array([-d[1], d[0]]) / np.linalg.norm(d)
        pa_test = mid + 1e-4 * n
        if not Path(np.array([verts[x] for x in faces[a]])).contains_point(pa_test):
            n = -n
        fn = (T[a] @ np.array([*(mid + 1e-3 * n), 1]))[:2] - (T[a] @ np.array([*mid, 1]))[:2]
        fn /= np.linalg.norm(fn)
        ts = np.linspace(0.03, 0.97, 33)
        Ps = P0[None] + ts[:, None] * (P1 - P0)[None]
        qp = Ps + 2e-4 * fn; qm = Ps - 2e-4 * fn
        inp = np.array([paths[k].contains_points(qp) for k in range(F)])
        inm = np.array([paths[k].contains_points(qm) for k in range(F)])
        for si in range(len(ts)):
            for k in np.nonzero(inp[:, si])[0]:
                if k in (a, b):
                    continue
                if inm[k, si]:
                    key = ('tt', min(a, b), max(a, b), k)
                    if key not in seen:
                        seen.add(key); ntk += 1
                        S.add(above(a, k) == above(b, k))
                else:
                    # find crease of k through point
                    p = Ps[si]
                    fk = faces[k]
                    for i in range(len(fk)):
                        e2 = frozenset((fk[i], fk[(i + 1) % len(fk)]))
                        q0 = (T[k] @ np.array([*verts[fk[i]], 1]))[:2]; q1 = (T[k] @ np.array([*verts[fk[(i + 1) % len(fk)]], 1]))[:2]
                        dd = q1 - q0; L2 = dd @ dd
                        t = (p - q0) @ dd / L2
                        if -1e-6 <= t <= 1 + 1e-6 and np.linalg.norm(q0 + t * dd - p) < 1e-6:
                            if len(fe[e2]) == 2 and edges[e2] in 'MV':
                                l = fe[e2][0] if fe[e2][1] == k else fe[e2][1]
                                if l in (a, b):
                                    continue
                                key = ('TT',) + tuple(sorted([tuple(sorted((a, b))), tuple(sorted((k, l)))]))
                                if key not in seen:
                                    seen.add(key); ntt += 1
                                    bc = z3.Xor(above(a, k), above(b, k))
                                    bd = z3.Xor(above(a, l), above(b, l))
                                    S.add(bc == bd)
                            break
    print('taco-tortilla', ntk, 'taco-taco', ntt)
    tri = set()
    for s in cells:
        for t in itertools.combinations(s, 3):
            tri.add(t)
    for i, j, k in tri:
        S.add(z3.Not(z3.And(above(i, j), above(j, k), above(k, i))))
        S.add(z3.Not(z3.And(above(j, i), above(k, j), above(i, k))))
    print('triples', len(tri), 'vars', len(X))
    # optional preferences "a>b" (a above b) given as extra argv, to pick among valid states
    for pref in sys.argv[3:]:
        a_, b_ = map(int, pref.split('>'))
        S.add(above(a_, b_))
    r = S.check()
    print('z3:', r)
    if r != z3.sat:
        return
    m = S.model()
    order = {}
    for (i, j), x in X.items():
        order[f'{i},{j}'] = bool(z3.is_true(m.eval(x, model_completion=True)))
    # robustness: is the top / bottom face of every cell the same in every valid state?
    def val(i, j):
        return bool(z3.is_true(m.eval(above(i, j), model_completion=True)))
    free = 0
    for c in cells:
        top = [f for f in c if all(val(f, g) for g in c if g != f)][0]
        bot = [f for f in c if all(val(g, f) for g in c if g != f)][0]
        alt = []
        for g in c:
            if g != top and S.check(z3.And([above(g, h) for h in c if h != g])) == z3.sat:
                alt.append(g)
        altb = []
        for g in c:
            if g != bot and S.check(z3.And([above(h, g) for h in c if h != g])) == z3.sat:
                altb.append(g)
        if alt or altb:
            free += 1
            print('  cell', c, 'top', top, 'alt tops', alt, '| bottom', bot, 'alt bottoms', altb)
    print('cells whose top/bottom face is NOT forced:', free)
    json.dump({'verts': verts, 'faces': faces, 'T': [t.tolist() for t in T], 'flip': flip,
               'order': order, 'cells': [list(map(int, c)) for c in cells],
               'adj': [(a, b, sorted(e), asg) for a, b, e, asg in adj]}, open(sys.argv[2], 'w'))
    print('saved')


main()
