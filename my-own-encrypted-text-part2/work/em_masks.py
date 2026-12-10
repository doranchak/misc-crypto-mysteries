"""How the masks were found, blind: estimate the distribution of K = cipher XOR plain by EM, using only a
byte-frequency model of Hungarian UTF-8 (Toldi canto I) and the ciphertext as posted (LF doubling undone,
spaces left as 0x20). Compares mask families by log-likelihood -> em_results.json.
Usage: /opt/homebrew/bin/python3.11 -I work/em_masks.py"""
import numpy as np, json, os, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
c = np.frombuffer(open(os.path.join(HERE, 'ct.bin'), 'rb').read(), dtype=np.uint8).astype(int)
pt = open(os.path.join(HERE, '..', '..', 'my-own-encrypted-text-hungarian', 'plaintext.txt'), 'rb').read()
x = np.arange(256)
P = np.full(256, 0.05)
for b in pt: P[b] += 1
P /= P.sum()
def rotl(v, s): return ((v << s) | (v >> (8 - s))) & 255
def em(masks, iters=800):
    T = np.array([P[x ^ k] for k in masks]); L = T[:, c]; w = np.full(len(masks), 1 / len(masks))
    for _ in range(iters):
        r = (w[:, None] * L) / (w @ L); w = r.mean(1)
    return w, float(np.log(w @ L).sum())
fam = {
    'one bit (Part 1)': [1 << b for b in range(8)],
    'two bits': [sum(1 << b for b in cm) for cm in itertools.combinations(range(8), 2)],
    'cyclic runs (57) + none': sorted({0} | {rotl((1 << L) - 1, s) for L in range(1, 9) for s in range(8)}),
    'any byte (256)': list(range(256)),
}
out = {'uniform': float(len(c) * np.log(1 / 256))}
for name, masks in fam.items():
    w, ll = em(masks)
    top = sorted(zip(w, masks), reverse=True)
    out[name] = {'masks': len(masks), 'loglik': round(ll, 1), 'top': [['%02X' % m, round(float(v), 3)] for v, m in top[:20]]}
    if name == 'any byte (256)':
        runs = set(fam['cyclic runs (57) + none'])
        out[name]['weight_outside_runs'] = round(float(sum(v for v, m in top if m not in runs)), 3)
json.dump(out, open(os.path.join(HERE, 'em_results.json'), 'w'), indent=1)
for k, v in out.items(): print(k, v if not isinstance(v, dict) else {kk: vv for kk, vv in v.items() if kk != 'top'}, (v['top'][:16] if isinstance(v, dict) else ''))
