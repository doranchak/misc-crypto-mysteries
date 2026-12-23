"""Quadgram scorer (colossus english_quadgrams.txt) + monoalphabetic substitution hill-climber."""
import math, random, numpy as np
QPATH = '/Users/doranchak/projects/github/colossus/ngram_data/english/english_quadgrams.txt'
_Q = None
def load():
    global _Q
    if _Q is None:
        q = np.full(26**4, 0.0)
        tot = 0; d = {}
        for line in open(QPATH):
            k, v = line.split(); d[k] = int(v); tot += int(v)
        floor = math.log10(0.01 / tot)
        q[:] = floor
        for k, v in d.items():
            i = ((ord(k[0])-65)*26 + ord(k[1])-65)*26*26 + (ord(k[2])-65)*26 + ord(k[3])-65
            q[i] = math.log10(v / tot)
        _Q = q
    return _Q
def score_idx(idx):
    q = load(); a = np.asarray(idx)
    if len(a) < 4: return -99.0
    g = ((a[:-3]*26 + a[1:-2])*26 + a[2:-1])*26 + a[3:]
    return float(q[g].sum())
def score(text):
    return score_idx([ord(c)-65 for c in text])
def solve_mono(ct_idx, restarts=20, iters=4000, seed=0):
    """ct_idx: list of ints 0..25. Returns (best score per quadgram, key list cipher->plain)."""
    rnd = random.Random(seed); q = load()
    ct = np.asarray(ct_idx); best = (-1e9, None)
    for r in range(restarts):
        key = list(range(26)); rnd.shuffle(key); k = np.array(key)
        cur = score_idx(k[ct])
        t = 0
        for it in range(iters):
            a, b = rnd.randrange(26), rnd.randrange(26)
            if a == b: continue
            k[a], k[b] = k[b], k[a]
            s = score_idx(k[ct])
            if s > cur or rnd.random() < math.exp((s - cur) / max(0.01, 2.0 * (1 - it/iters))):
                cur = s
            else:
                k[a], k[b] = k[b], k[a]
        # final greedy polish
        improved = True
        while improved:
            improved = False
            for a in range(26):
                for b in range(a+1, 26):
                    k[a], k[b] = k[b], k[a]
                    s = score_idx(k[ct])
                    if s > cur + 1e-9: cur = s; improved = True
                    else: k[a], k[b] = k[b], k[a]
        if cur > best[0]: best = (cur, k.copy())
    return best[0] / max(1, len(ct)-3), list(best[1])
