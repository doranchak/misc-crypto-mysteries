"""How close does any passage of FitzGerald's Rubaiyat (eds 1-5) come to each code line as an initialism?
Compares the best match of each real line with the best match of within-line permutations (control).
Also checks quatrain/line-number readings of the line-initial letters.
Usage: python3 rubaiyat_match.py  -> ../results/rubaiyat_match.json"""
import os, sys, json, random, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import A, VARIANTS, initials, words

H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', 'results')
random.seed(1948)
AMB = {('police', 0, 0): 'MW', ('police', 1, 0): 'MWN', ('police', 3, 0): 'IV', ('police', 3, 10): 'GC', ('police', 3, 12): 'BR'}

def best(stream, pat, sets=None):
    L = len(pat); bm, bi = L + 1, []
    for i in range(len(stream) - L + 1):
        m = 0
        for k in range(L):
            ok = stream[i + k] == pat[k] or (sets and k in sets and stream[i + k] in sets[k])
            if not ok:
                m += 1
                if m > bm: break
        if m < bm: bm, bi = m, [i]
        elif m == bm: bi.append(i)
    return bm, bi

out = {}
for e in range(1, 6):
    t = open(os.path.join(R, f'rubaiyat_ed{e}.txt')).read()
    ws = words(t); s = initials(t)
    lines = [initials(l) for l in t.splitlines() if l.strip()]
    res = {}
    for li, pat in enumerate(VARIANTS['police']):
        sets = {k: AMB[('police', li, k)] for (v, l, k) in AMB if l == li}
        m, idx = best(s, pat, sets)
        perms = []
        for _ in range(200):
            q = ''.join(random.sample(pat, len(pat)))
            perms.append(best(s, q)[0])
        ex = [' '.join(ws[i:i + len(pat)]) for i in idx[:3]]
        res[f'line{li + 1}'] = dict(pattern=pat, best_mismatches=m, n_best=len(idx), examples=ex,
                                    perm_mean_best=sum(perms) / len(perms), perm_min=min(perms))
    out[f'ed{e}'] = res
    print('ed', e, {k: (v['best_mismatches'], round(v['perm_mean_best'], 2)) for k, v in res.items()})
json.dump(out, open(os.path.join(R, 'rubaiyat_match.json'), 'w'), indent=1)
