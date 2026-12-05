"""Collect statistics for the report: counts, IC, periodic IC, lag coincidences,
best Vigenere/Beaufort score per period for the real text and a shuffled null."""
import sys, os, json, random, collections
SCR = sys.argv[1]  # scratch dir with dl/quijote.txt and quad.pkl
os.chdir(SCR); sys.path.insert(0, SCR)
import lm, numpy as np
ct = ''.join(c for c in open('ct.txt').read() if c.isalpha())
C = np.array([ord(c) - 65 for c in ct]); n = len(C)
out = {'ct': ct, 'n': n}
cnt = collections.Counter(ct)
out['counts'] = {chr(65 + i): cnt.get(chr(65 + i), 0) for i in range(26)}
t = lm.norm(open('dl/quijote.txt', encoding='utf-8').read())
f = np.array([t.count(chr(65 + i)) for i in range(26)], float); f /= f.sum()
out['spanish_freq'] = {chr(65 + i): round(float(f[i]), 5) for i in range(26)}
out['spanish_ic'] = round(float((f * f).sum()), 4)
def ic(a):
    c = np.bincount(a, minlength=26); m = len(a); return float((c * (c - 1)).sum() / (m * (m - 1)))
out['ic'] = round(ic(C), 4)
out['pic'] = [round(float(np.mean([ic(C[k::p]) for k in range(p)])), 4) for p in range(1, 31)]
out['lag'] = [int((C[l:] == C[:-l]).sum()) for l in range(1, 61)]
def dec(C, key, mode):
    K = np.array(key)[np.arange(len(C)) % len(key)]
    return (C - K) % 26 if mode == 'vig' else (K - C) % 26
def solve(C, p, mode, restarts):
    best = -1e9
    for r in range(restarts):
        key = [random.randrange(26) for _ in range(p)]
        s = lm.score_arr(dec(C, key, mode)); imp = True
        while imp:
            imp = False
            for i in range(p):
                for v in range(26):
                    if v == key[i]: continue
                    k2 = key[:]; k2[i] = v; s2 = lm.score_arr(dec(C, k2, mode))
                    if s2 > s: s, key, imp = s2, k2, True
        best = max(best, s)
    return round(best / (len(C) - 3), 3)
random.seed(4)
Cs = np.random.default_rng(9).permutation(C)
out['vig_by_period'] = []
for p in range(1, 31):
    rs = 5 if p < 15 else 3
    out['vig_by_period'].append({'p': p, 'vig': solve(C, p, 'vig', rs), 'beau': solve(C, p, 'beau', rs),
                                 'null_vig': solve(Cs, p, 'vig', rs)})
    print(out['vig_by_period'][-1], flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'summary.json'), 'w'), indent=1)
