"""What drives the choice of flipped bit?  Tests on keystream.txt (one digit 0-7 per byte).
Writes keystream_tests.json for the report.  Usage: python -I keystream_tests.py"""
import collections, math, random, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
R = lambda f: os.path.join(HERE, '..', f)
kb = [int(ch) for ch in open(R('keystream.txt')).read().strip()]
p = open(R('plaintext.txt'), 'rb').read()
n = len(kb)
random.seed(1)

def H(pairs):
    j = collections.Counter(pairs); m = collections.Counter(a for a, b in pairs); N = len(pairs)
    return -sum(v / N * math.log2(v / m[a]) for (a, b), v in j.items())

def shuffled_H(feat, reps=5):
    out = []
    for _ in range(reps):
        f = feat[:]; random.shuffle(f); out.append(H(list(zip(f, kb))))
    return sum(out) / reps

res = {}
fr = collections.Counter(kb)
res['hist'] = [fr[b] for b in range(8)]
res['H0'] = -sum(v / n * math.log2(v / n) for v in fr.values())

# 1. periodicity: match rate of kb[i] == kb[i+L] relative to chance, L < 2600
exp = sum((v / n) ** 2 for v in fr.values())
per = sorted((sum(kb[i] == kb[i + L] for i in range(n - L)) / (n - L) / exp, L) for L in range(1, 2600))
res['period_best'] = [[round(r, 3), L] for r, L in per[::-1][:3]]

# 2. dependence on the plaintext byte at the same position and at lags -8..8
feats = {}
for lag in range(-8, 9):
    f = [p[i - lag] if 0 <= i - lag < n else -1 for i in range(n)]
    feats['plain lag %d' % lag] = f
col, c = [], 0
for x in p:
    col.append(c); c = 0 if x == 10 else c + 1
feats['column in line'] = col
feats['byte index mod 8'] = [i % 8 for i in range(n)]
feats['byte index mod 256'] = [i % 256 for i in range(n)]
res['dependence'] = {k: [round(H(list(zip(f, kb))), 4), round(shuffled_H(f), 4)] for k, f in feats.items()}

# 3. first-order Markov structure (obs / expected ratios) and cross-validated gain
t = collections.Counter(zip(kb, kb[1:]))
res['markov_ratio'] = [[round(t[(a, b)] / (fr[a] * fr[b] / n), 2) for b in range(8)] for a in range(8)]
res['markov_counts'] = [[t[(a, b)] for b in range(8)] for a in range(8)]

def xent(train, test, order, alpha=0.5):
    cnt = collections.defaultdict(collections.Counter)
    for i in range(order, len(train)): cnt[tuple(train[i - order:i])][train[i]] += 1
    uni = collections.Counter(train); N = len(train); tot = 0
    for i in range(order, len(test)):
        cc = cnt[tuple(test[i - order:i])]; s = sum(cc.values())
        pu = (uni[test[i]] + 1) / (N + 8)
        tot += -math.log2((cc[test[i]] + alpha * 8 * pu) / (s + alpha * 8))
    return tot / (len(test) - order)
h = n // 2
res['xent_by_order'] = [round((xent(kb[:h], kb[h:], o) + xent(kb[h:], kb[:h], o)) / 2, 4) for o in range(4)]

# 4. longest repeated run vs. simulations of the fitted Markov chain
def longest(seq):
    s = ''.join(map(str, seq)); L = 1
    while True:
        seen = set(); hit = False
        for i in range(len(s) - L):
            x = s[i:i + L + 1]
            if x in seen: hit = True; break
            seen.add(x)
        if not hit: return L
        L += 1
rows = {a: [t[(a, b)] for b in range(8)] for a in range(8)}
sims = []
for _ in range(40):
    x = [kb[0]]
    for i in range(n - 1): x.append(random.choices(range(8), weights=rows[x[-1]])[0])
    sims.append(longest(x))
res['longest_repeat'] = longest(kb)
res['longest_repeat_sims'] = sorted(sims)
s = ''.join(map(str, kb))
L = res['longest_repeat']; seen = {}
for i in range(n - L + 1):
    if s[i:i + L] in seen: res['longest_repeat_where'] = [seen[s[i:i + L]], i, s[i:i + L]]; break
    seen[s[i:i + L]] = i
json.dump(res, open(os.path.join(HERE, 'keystream_tests.json'), 'w'), indent=1)
print(json.dumps({k: v for k, v in res.items() if k not in ('markov_counts',)}, indent=0)[:3000])
