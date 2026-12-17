"""Lead 1: the first trigram as a header.
(1) The community's digit pattern d0(k) = d1(k+1) + 1 (cyclic, internal order), 8 of 9.
    Null: draw 9 headers from the observed first-trigram constraints (27..82, distinct) and
    count how many relations of the same kind (digit a of k vs digit b of k+lag, offset c,
    either direction) reach >= 8 of 9. Gives a look-elsewhere-corrected p.
(2) Header ~ a*f + b (mod 83 and mod 125) for simple per-message features f; count exact
    fits vs. shuffled headers."""
import sys, os, json, random, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from noita import load, load_lines, NAMES
HERE = os.path.dirname(os.path.abspath(__file__))
M = load(); L = load_lines()
H = [M[n][0] for n in NAMES]
dig = lambda v: (v // 25, (v // 5) % 5, v % 5)

def relations(hs):
    """all relations digit a(k) == digit b(k+lag) + c, lag 1..4 cyclic; return best count per relation"""
    D = [dig(v) for v in hs]; out = {}
    for a, b, lag, c in itertools.product(range(3), range(3), range(1, 5), range(-3, 4)):
        if a == b and c == 0: continue
        n = sum(1 for k in range(9) if D[k][a] == D[(k + lag) % 9][b] + c)
        out[(a, b, lag, c)] = n
    return out

obs = relations(H)
key = (0, 1, 1, 1)
print('observed pattern d0(k)=d1(k+1)+1 holds for', obs[key], 'of 9; best other relation:', max(v for k, v in obs.items() if k != key))
hits = sorted(((v, k) for k, v in obs.items() if v >= 7), reverse=True)
print('relations holding >= 7/9 in the real headers:', hits)
rng = random.Random(1); T = 20000; ge_any = ge_spec = 0
for _ in range(T):
    hs = rng.sample(range(27, 83), 9)
    r = relations(hs)
    ge_any += max(r.values()) >= 8; ge_spec += r[key] >= 8
p_spec, p_any = ge_spec / T, ge_any / T
print('P(this exact relation >= 8/9) = %.5f ; P(any of the %d relations >= 8/9) = %.4f' % (p_spec, len(obs), p_any))

# (2) features
feat = {
 'index (internal order 0-8)': list(range(9)),
 'East/West number (1-5)': [int(n[1]) for n in NAMES],
 'length in trigrams': [len(M[n]) for n in NAMES],
 'length - 1': [len(M[n]) - 1 for n in NAMES],
 'sum of trigrams after header': [sum(M[n][1:]) for n in NAMES],
 'last trigram': [M[n][-1] for n in NAMES],
 'last trigram of previous message': [M[NAMES[k - 1]][-1] for k in range(9)],
 'second trigram of next message ': [M[NAMES[(k + 1) % 9]][1] for k in range(9)],
 'number of distinct values': [len(set(M[n])) for n in NAMES],
 'number of eyes': [sum(len(l) for l in L[n]) for n in NAMES],
 'header of previous message': [H[k - 1] for k in range(9)],
}
def best_fit(y, x, mod):
    best = (0, None)
    for a in range(mod):
        for b in range(mod):
            n = sum(1 for xi, yi in zip(x, y) if (a * xi + b) % mod == yi % mod)
            if n > best[0]: best = (n, (a, b))
    return best
res = {}
for mod in (83, 125):
    for name, x in feat.items():
        n, ab = best_fit(H, x, mod)
        null = []
        for _ in range(40):
            hs = rng.sample(range(27, 83), 9); null.append(best_fit(hs, x, mod)[0])
        res['%s mod %d' % (name, mod)] = dict(best=n, ab=ab, null_max=max(null), null_mean=sum(null) / len(null))
        print('%-40s mod %3d: best fit %d/9 (a,b)=%s ; random headers: mean %.1f, max %d' % (name, mod, n, ab, sum(null) / len(null), max(null)))
json.dump(dict(headers=H, digits=[dig(v) for v in H], pattern_count=obs[key], p_exact=p_spec, p_any=p_any,
               n_relations=len(obs), strong=[(v, list(k)) for v, k in hits], features=res),
          open(os.path.join(HERE, 'header.json'), 'w'), indent=1)
