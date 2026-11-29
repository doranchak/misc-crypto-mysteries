"""Noise-tolerant simulated-annealing solver for a word-divided monoalphabetic cipher.
Score = sum over words of [char-trigram log-prob with boundaries] + dictionary bonus.
usage: python sa_solver.py <wordlist> "<cipher words>" [restarts] [seed] [homophonic 0/1]"""
import sys, math, random, collections, unicodedata
wl, ctext = sys.argv[1], sys.argv[2]
RESTARTS = int(sys.argv[3]) if len(sys.argv) > 3 else 30
SEED = int(sys.argv[4]) if len(sys.argv) > 4 else 1
HOMO = len(sys.argv) > 5 and sys.argv[5] == '1'

def norm(w):
    w = unicodedata.normalize('NFD', w.lower())
    w = ''.join(c for c in w if unicodedata.category(c) != 'Mn').replace('ς', 'σ')
    return w if w.isalpha() else None

freq = collections.Counter()
for i, line in enumerate(open(wl, encoding='utf8')):
    p = line.split()
    if len(p) != 2: continue
    w = norm(p[0])
    if w: freq[w] += int(p[1])
    if i > 50000: break
tot = sum(freq.values())
alpha = sorted({c for w in list(freq)[:5000] for c in w})
# trigram model with boundary '^' '$'
tri = collections.Counter(); bi = collections.Counter()
for w, f in freq.items():
    s = '^^' + w + '$'
    wt = math.log(1 + f)  # damped weights
    for k in range(2, len(s)):
        tri[s[k-2:k+1]] += wt; bi[s[k-2:k]] += wt
V = len(alpha) + 1
def tlp(a, b, c):
    return math.log((tri[a+b+c] + 0.05) / (bi[a+b] + 0.05 * V))
dict_lp = {w: math.log(f / tot) for w, f in freq.items() if f > 0}
WB = 1.5  # weight of dictionary bonus

words = ctext.split()
glyphs = sorted({g for w in words for g in w})

def score(key):
    s = 0.0
    for w in words:
        p = ''.join(key[g] for g in w)
        t = '^^' + p + '$'
        s += sum(tlp(t[k-2], t[k-1], t[k]) for k in range(2, len(t)))
        if p in dict_lp: s += WB * max(0, dict_lp[p] + 16)  # bonus for common words
    return s

rng = random.Random(SEED)
best_overall = (-1e18, None)
for r in range(RESTARTS):
    if HOMO:
        key = {g: rng.choice(alpha) for g in glyphs}
    else:
        perm = rng.sample(alpha, len(glyphs)) if len(alpha) >= len(glyphs) else [rng.choice(alpha) for _ in glyphs]
        key = dict(zip(glyphs, perm))
    cur = score(key); best = (cur, dict(key))
    T = 8.0
    for it in range(12000):
        g = rng.choice(glyphs); old = key[g]
        new = rng.choice(alpha)
        if new == old: continue
        if not HOMO:
            other = next((h for h in glyphs if key[h] == new), None)
            key[g] = new
            if other: key[other] = old
        else:
            key[g] = new
        sc = score(key)
        if sc >= cur or rng.random() < math.exp((sc - cur) / T):
            cur = sc
            if cur > best[0]: best = (cur, dict(key))
        else:
            key[g] = old
            if not HOMO and other: key[other] = new
        T = max(0.05, T * 0.9995)
    if best[0] > best_overall[0]: best_overall = best
    if r < 3 or r == RESTARTS - 1:
        pass
sc, key = best_overall
print(round(sc, 1), ' '.join(''.join(key[g] for g in w) for w in words))
