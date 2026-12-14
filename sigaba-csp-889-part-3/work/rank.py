"""Rank phase-1 configurations by per-lane calibrated tail probability.

For every lane l the per-configuration maxima over all ~1e6 configurations form
an empirical null distribution (the genuine configuration is one point among a
million). The tail beyond the top 0.5% is modelled as exponential (fitted on
the top 0.5%..0.05%), so extreme values get finite, comparable p-values.

usage: python rank.py p1_all.txt.lanes.bin out.txt K [genuine.lanes.bin]
"""
import sys, numpy as np

SCALE = 8.0
rec = np.dtype([('cfg', '<i4'), ('lm', '<i2', 32)])
d = np.fromfile(sys.argv[1], dtype=rec)
_, ui = np.unique(d['cfg'], return_index=True)
d = d[np.sort(ui)]
X = d['lm'].astype(np.float64) / SCALE          # (n, 32)
n, M = X.shape
print('configs', n)

def tail_model(col):
    s = np.sort(col)[::-1]
    k0 = max(20, int(0.005 * len(s)))             # top 0.5%
    k1 = max(5, int(0.0005 * len(s)))             # top 0.05%
    x0 = s[k0]
    beta = np.mean(s[:k0] - x0)                   # exponential MLE over top 0.5%
    return s, x0, k0, beta

models = [tail_model(X[:, l]) for l in range(M)]

def logp(x, l):
    """log10 survival probability of lane-l maximum >= x"""
    s, x0, k0, beta = models[l]
    N = len(s)
    if x <= x0:
        # empirical
        r = np.searchsorted(-s, -x, side='right')  # number of values >= x
        return np.log10(max(r, 1) / N)
    return np.log10(k0 / N) - (x - x0) / beta / np.log(10)

def score_rows(Xr):
    out = np.empty(len(Xr)); lane = np.empty(len(Xr), int)
    for i, row in enumerate(Xr):
        lp = np.array([logp(row[l], l) for l in range(M)])
        j = lp.argmin(); out[i] = lp[j] + np.log10(M); lane[i] = j
    return out, lane

# candidate pre-selection: anything in the top 0.5% of some lane
cand = np.zeros(n, bool)
for l in range(M):
    cand |= X[:, l] >= models[l][1]
idx = np.nonzero(cand)[0]
print('pre-selected', len(idx))
sc, ln = score_rows(X[idx])
o = np.argsort(sc)
K = int(sys.argv[3])
with open(sys.argv[2], 'w') as f:
    for j in o[:K]:
        i = idx[j]
        f.write('%d %d %d %.3f %.2f\n' % (d['cfg'][i], int(round(X[i, ln[j]] * SCALE)), ln[j], sc[j], X[i].max()))
print('lane tails (x0, beta):', ' '.join('%d:%.1f/%.2f' % (l, models[l][1], models[l][3]) for l in range(M)))
print('top 10:')
for j in o[:10]:
    i = idx[j]
    print('  cfg %7d lane %2d score %.2f  log10p %.2f  expected-rank %.3g  rawmax %.2f' % (d['cfg'][i], ln[j], X[i, ln[j]], sc[j], 10 ** sc[j] * n, X[i].max()))
if len(sys.argv) > 4:
    g = np.fromfile(sys.argv[4], dtype=rec)
    G = g['lm'].astype(np.float64) / SCALE
    gs, gl = score_rows(G)
    ranks = np.array([(sc < v).sum() for v in gs])   # rank among pre-selected null configs
    print('simulated genuine configs: log10p quantiles', np.percentile(gs, [0, 25, 50, 75, 90, 95, 100]).round(2))
    print('  implied rank among the challenge configs: ', np.sort(ranks)[-10:], ' (max over sims)')
    print('  fraction with rank < 100: %.2f, < 1000: %.2f, < 10000: %.2f' % ((ranks < 100).mean(), (ranks < 1000).mean(), (ranks < 10000).mean()))
