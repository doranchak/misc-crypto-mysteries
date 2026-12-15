"""Expected number of near-matches in the Gutenberg scan under an independent-initials model,
compared with the observed histogram -> ../results/indep_expect.json"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, '..', 'results')
S = json.load(open(os.path.join(R, 'scan_summary.json')))
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
init = S['totals']['init']; N = S['totals']['words']; tot = sum(init)
f = {A[i]: init[i] / tot for i in range(26)}
PAT = {'L1': ['MW'] + list('RGOABABD'), 'L2x': ['MW'] + list('LIAOI'),
       'L3': ['MWN'] + list('TBIMPANETP'), 'L4': list('MLIABOAIAQC'),
       'L4noO': list('MLIABAIAQC'), 'L5': ['IV'] + list('TTMTSAMST') + ['GC', 'A', 'BR']}
out = {}
for name, sets in PAT.items():
    dist = [1.0]                       # dist[k] = P(k mismatches so far)
    for s in sets:
        p = sum(f[c] for c in s)
        nd = [0.0] * (len(dist) + 1)
        for k, v in enumerate(dist):
            nd[k] += v * p; nd[k + 1] += v * (1 - p)
        dist = nd
    hist = S['histograms'][name]
    out[name] = {k: {'expected': N * dist[int(k)], 'observed': hist[k]} for k in hist}
    print(name, ' '.join('k=%s exp=%.1f obs=%d' % (k, v['expected'], v['observed']) for k, v in out[name].items()))
json.dump(out, open(os.path.join(R, 'indep_expect.json'), 'w'), indent=1)
