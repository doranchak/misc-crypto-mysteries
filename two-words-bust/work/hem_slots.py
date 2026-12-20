"""Turn the bottom-edge profile into hem slots.
1. Fit the 'top level' baseline (a parabola, the curved front of the bust's base seen from slightly above)
   through the tips of the high teeth / flats, and the level step.
2. Measure every transition (where the profile crosses the midpoint between two flat levels) and fit
   a uniform slot grid to them.
3. Read one digit per slot (depth below the top level, in steps)."""
import json
import numpy as np

d = json.load(open('results/silhouette.json'))
b = {int(k): v for k, v in d['bottom'].items()}
X = np.arange(176, 1024)
Y = np.array([b[x] for x in X])

def yb(x):
    x0 = int(np.floor(x)); f = x - x0
    return b[x0] * (1 - f) + b[x0 + 1] * f

# --- step 1: baseline + step by least squares on flat-ish samples with integer levels (iterate)
c, k, s = 1035.9, -1.703e-4, 15.4
for it in range(6):
    dx = X - 599.5
    L = (Y - (c + k * dx ** 2)) / s
    lev = np.round(L)
    flat = (np.abs(np.gradient(Y)) < 0.25) & (np.abs(L - lev) < 0.25)
    A = np.c_[np.ones(flat.sum()), dx[flat] ** 2, lev[flat]]
    sol, *_ = np.linalg.lstsq(A, Y[flat], rcond=None)
    c, k, s = sol
res = Y[flat] - (c + k * (X[flat] - 599.5) ** 2 + s * lev[flat])
print('baseline: y_top(x) = %.2f %+.4e*(x-599.5)^2 ; level step = %.2f px ; fit rms %.2f px on %d flat samples'
      % (c, k, s, res.std(), flat.sum()))
dx = X - 599.5
L = (Y - (c + k * dx ** 2)) / s

# --- step 2: transitions between consecutive flat runs
runs = []; cur = None
for x, l in zip(X, L):
    r = int(np.round(l))
    if abs(l - r) < 0.12:
        if cur and cur[0] == r and x - cur[2] <= 2: cur[2] = x
        else:
            if cur: runs.append(tuple(cur))
            cur = [r, x, x]
if cur: runs.append(tuple(cur))
runs = [r for r in runs if r[2] - r[1] >= 6]
trans = []
for (l1, a1, e1), (l2, a2, e2) in zip(runs, runs[1:]):
    if l1 == l2: continue
    mid = (l1 + l2) / 2
    seg = [(x, l) for x, l in zip(X, L) if e1 <= x <= a2]
    for (xa, la), (xb, lb) in zip(seg, seg[1:]):
        if (la - mid) * (lb - mid) <= 0 and la != lb:
            trans.append((xa + (mid - la) / (lb - la), l1, l2)); break
tx = np.array([t[0] for t in trans])
# fit uniform grid: boundary = x0 + w*n with integer n
best = None
for w in np.arange(25.5, 27.5, 0.001):
    n = np.round((tx - 599.5) / w)
    x0 = np.mean(tx - n * w)
    r = tx - (x0 + n * w)
    e = np.sqrt(np.mean(r ** 2))
    if best is None or e < best[0]: best = (e, w, x0, n)
e, w, x0, n = best
print('transitions found:', len(tx))
print('uniform grid fit: width %.3f px, a boundary at x = %.2f (image centre is 599.5), rms residual %.2f px' % (w, x0, e))
for (t, l1, l2), nn in zip(trans, n):
    print('  transition %d->%d at x=%.1f  grid boundary %+d  residual %+.2f' % (l1, l2, t, int(nn), t - (x0 + nn * w)))
# walls
print('outermost boundaries: left %.1f (n=-16), right %.1f (n=+16)' % (x0 - 16 * w, x0 + 16 * w))

# --- step 3: digits
digs = []; raw = []
for j in range(32):
    cx = x0 + w * (j - 16 + 0.5)
    vals = [(yb(cx + o) - (c + k * (cx + o - 599.5) ** 2)) / s for o in (-4, -2, 0, 2, 4)]
    raw.append(float(np.mean(vals))); digs.append(int(np.round(np.mean(vals))))
print('slot depth (levels):', ' '.join('%.2f' % v for v in raw))
print('max |reading - integer| = %.3f' % max(abs(v - round(v)) for v in raw))
print('DIGITS', ''.join(map(str, digs)))
json.dump(dict(baseline=dict(c=c, k=k, step=s), grid=dict(width=w, x0=x0, slots=32,
          left=x0 - 16 * w, right=x0 + 16 * w), raw=raw, digits=digs,
          transitions=[dict(x=t, frm=l1, to=l2) for t, l1, l2 in trans]),
          open('results/hem_slots.json', 'w'), indent=1)
