"""Test the Cassiopeia reading: fit the five W stars (beta..epsilon Cas) to the
symbol's five zigzag vertices with a similarity transform, then ask whether any
bright stars land on the four dots. Uses the Yale Bright Star Catalogue (BSC5)."""
import gzip, json, numpy as np
rng = np.random.default_rng(1970)

stars = []
for line in gzip.open('work/bsc5.dat.gz', 'rt', encoding='latin-1'):
    if len(line) < 107 or not line[75:77].strip(): continue
    try: vm = float(line[102:107])
    except ValueError: continue
    ra = (int(line[75:77]) + int(line[77:79]) / 60 + float(line[79:83]) / 3600) * 15
    de = int(line[84:86]) + int(line[86:88]) / 60 + int(line[88:90]) / 3600
    if line[83] == '-': de = -de
    stars.append((int(line[0:4]), line[4:14].strip(), ra, de, vm))
HR = {s[0]: s for s in stars}
W = [21, 168, 264, 403, 542]          # beta, alpha, gamma, delta, epsilon Cas
names = ['β Cas (Caph)', 'α Cas (Schedar)', 'γ Cas', 'δ Cas (Ruchbah)', 'ε Cas (Segin)']
ra0 = np.mean([HR[h][2] for h in W]); de0 = np.mean([HR[h][3] for h in W])

def gnomonic(ra, de):
    a, d, a0, d0 = map(np.radians, (ra, de, ra0, de0))
    c = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(a - a0)
    x = np.cos(d) * np.sin(a - a0) / c
    y = (np.cos(d0) * np.sin(d) - np.sin(d0) * np.cos(d) * np.cos(a - a0)) / c
    return np.degrees(-x), np.degrees(y)   # east to the left, as seen looking up

def procrustes(A, B, reflect=False):
    """similarity transform taking A onto B (paired points); returns rms/size, transform"""
    ma, mb = A.mean(0), B.mean(0); A0, B0 = A - ma, B - mb
    U, S, Vt = np.linalg.svd(A0.T @ B0)
    R = U @ Vt
    if np.linalg.det(R) < 0 and not reflect:
        U[:, -1] *= -1; S[-1] *= -1; R = U @ Vt
    s = S.sum() / (A0 ** 2).sum()
    res = B0 - s * A0 @ R
    size = np.sqrt((B0 ** 2).sum(1).mean())
    return np.sqrt((res ** 2).sum(1).mean()) / size, (ma, mb, s, R)

def apply(T, P):
    ma, mb, s, R = T
    return (P - ma) @ R * s + mb

trace = json.load(open('data/trace_raw.json'))
out = {'W_stars': [], 'copies': {}}
for h, nm in zip(W, names):
    x, y = gnomonic(HR[h][2], HR[h][3])
    out['W_stars'].append(dict(hr=h, name=nm, vmag=HR[h][4], x=round(float(x), 4), y=round(float(y), 4)))
Wxy = np.array([[s['x'], s['y']] for s in out['W_stars']])
field = [s for s in stars if s[4] <= 5.0]
def sep(ra, de):
    a, d, a0, d0 = map(np.radians, (ra, de, ra0, de0))
    return np.degrees(np.arccos(np.clip(np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(a - a0), -1, 1)))
keep = np.array([sep(s[2], s[3]) < 30 for s in field])
fxy = np.array([gnomonic(s[2], s[3]) for s in field])
field = [s for s, k in zip(field, keep) if k]; fxy = fxy[keep]

def zigzag_null(n):
    """random 'M' zigzags: 5 vertices, alternating low/high, increasing x"""
    xs = np.sort(rng.uniform(0, 1, (n, 5)), axis=1)
    lo = rng.uniform(0, 0.6, (n, 3)); hi = rng.uniform(0.4, 1, (n, 2))
    ys = np.c_[lo[:, 0], hi[:, 0], lo[:, 1], hi[:, 1], lo[:, 2]]
    return np.stack([xs, ys], -1)

null = zigzag_null(20000)
for copy in ('card', 'envelope'):
    V = np.array(trace[copy]['vertices']) * [1, -1]          # y up
    D = np.array(trace[copy]['dots']) * [1, -1]
    best = None
    for order in ('β→ε', 'ε→β'):
        A = Wxy if order == 'β→ε' else Wxy[::-1]
        for refl in (False, True):
            e, T = procrustes(A, V, refl)
            if best is None or e < best[0]: best = (e, order, refl, T, A)
    e, order, refl, T, A = best
    # null: how often does a random zigzag fit this copy as well?
    nerr = np.array([procrustes(z, V, False)[0] for z in null[:5000]])
    pct = float((nerr <= e).mean())
    # dots: nearest field star (V<=5) after the same transform
    F = apply(T, fxy if order == 'β→ε' else fxy)
    width = np.ptp(V[:, 0])
    dots = []
    for d in D:
        dist = np.hypot(*(F - d).T); i = int(np.argmin(dist))
        isW = field[i][0] in W
        dots.append(dict(dot=[round(float(d[0]), 1), round(float(-d[1]), 1)], nearest=field[i][1] or ('HR %d' % field[i][0]),
                         vmag=field[i][4], dist_frac_width=round(float(dist[i] / width), 3), is_W_star=isW))
    # chance: for a random point in the symbol's bounding box, how close is the nearest non-W star?
    nonW = np.array([f for f, s in zip(F, field) if s[0] not in W])
    bx = rng.uniform(V[:, 0].min(), V[:, 0].max(), 4000); by = rng.uniform(V[:, 1].min() - 0.3 * width, V[:, 1].max(), 4000)
    rnd = np.min(np.hypot(nonW[:, 0][None] - bx[:, None], nonW[:, 1][None] - by[:, None]), axis=1) / width
    proj = [dict(name=s[1] or 'HR %d' % s[0], hr=s[0], vmag=s[4], x=round(float(p[0]), 1), y=round(float(-p[1]), 1))
            for s, p in zip(field, F) if -0.4 * width < p[0] - V[:, 0].min() < 1.4 * width and abs(p[1] - V[:, 1].mean()) < 0.9 * width]
    out['copies'][copy] = dict(rms_over_size=round(float(e), 4), order=order, mirrored=refl,
                               null_percentile=round(pct, 4), null_median=round(float(np.median(nerr)), 4),
                               W_fitted=[[round(float(a), 1), round(float(-b), 1)] for a, b in apply(T, A)],
                               dots=dots, median_random_point_nearest=round(float(np.median(rnd)), 3), stars_in_view=proj)
    print(copy, 'rms/size=%.3f' % e, order, 'mirrored' if refl else 'sky-view', 'null pct=%.3f median=%.3f' % (pct, np.median(nerr)))
    for dd in dots: print('   dot', dd)
    print('   random point -> nearest star median %.3f widths' % np.median(rnd), 'stars in view', len(proj))
# calibration: how far apart are Zodiac's own two copies? and other reference shapes
Vc = np.array(trace['card']['vertices']) * [1, -1]; Ve = np.array(trace['envelope']['vertices']) * [1, -1]
out['card_vs_envelope'] = round(float(procrustes(Vc, Ve)[0]), 4)
c30, s30 = np.cos(np.radians(30)), 0.5
ref = {'regular zigzag (1-pentene skeletal formula, 120° angles)': np.array([[0, 0], [c30, s30], [2 * c30, 0], [3 * c30, s30], [4 * c30, 0]]),
       'regular zigzag, 109.5° angles': None}
a = np.radians(109.5 / 2); ref['regular zigzag, 109.5° angles'] = np.array([[0, 0], [np.sin(a), np.cos(a)], [2 * np.sin(a), 0], [3 * np.sin(a), np.cos(a)], [4 * np.sin(a), 0]])
out['reference_shapes'] = {}
for k, A in ref.items():
    out['reference_shapes'][k] = {c: round(float(procrustes(A, np.array(trace[c]['vertices']) * [1, -1])[0]), 4) for c in ('card', 'envelope')}
print('card vs envelope', out['card_vs_envelope']); print(out['reference_shapes'])
json.dump(out, open('data/cassiopeia.json', 'w'), ensure_ascii=False, indent=1)
