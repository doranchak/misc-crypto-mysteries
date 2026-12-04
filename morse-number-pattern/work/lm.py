"""Interpolated 1-4 gram character LM (27 symbols: space + A-Z) and a substitution annealer."""
import numpy as np, math, random, re
W = '/Users/doranchak/projects/github/misc-crypto-mysteries/morse-number-pattern/work/'
ALPHA = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def corpus():
    txt = open('/Users/doranchak/projects/github/misc-crypto-mysteries/xqcp-arg-string/work/en_corpus.txt').read().upper()
    return ' '.join(re.sub('[^A-Z]', ' ', txt).split())
class LM:
    def __init__(self, text, lam=(0.4, 0.3, 0.2, 0.1)):
        V = 27; self.V = V
        s = np.array([0 if c == ' ' else ord(c) - 64 for c in text], dtype=np.int64)
        def counts(k):
            ids = np.zeros(len(s) - k + 1, dtype=np.int64)
            for j in range(k): ids = ids * V + s[j:len(s) - k + 1 + j]
            return np.bincount(ids, minlength=V ** k).astype(float).reshape((V,) * k)
        c1, c2, c3, c4 = (counts(k) for k in (1, 2, 3, 4))
        p1 = (c1 + 1) / (c1.sum() + V)
        def cond(c):
            d = c.sum(axis=-1, keepdims=True); return np.where(d > 0, c / np.maximum(d, 1), 1.0 / V)
        l4, l3, l2, l1 = lam
        P = l4 * cond(c4) + l3 * cond(c3)[None] + l2 * cond(c2)[None, None] + l1 * p1[None, None, None]
        self.lp = np.log(P).ravel()
    def score_ids(self, ids):
        V = self.V; a = np.concatenate([[0, 0, 0], ids, [0]])
        k = ((a[:-3] * V + a[1:-2]) * V + a[2:-1]) * V + a[3:]
        return float(self.lp[k].sum())
def anneal(lm, seq, iters=20000, seed=0, injective=True):
    """seq: list of symbol ids (>=1) or 0 for space. Returns best (score, key array)."""
    rnd = random.Random(seed)
    seq = np.array(seq); syms = sorted(set(seq[seq > 0].tolist()))
    S = max(syms) + 1
    key = np.zeros(S, dtype=np.int64)
    letters = list(range(1, 27)); rnd.shuffle(letters)
    for i, s in enumerate(syms): key[s] = letters[i % 26]
    def sc(k): return lm.score_ids(k[seq] * (seq > 0))
    cur = sc(key); best = (cur, key.copy())
    T0 = 0.12 * len(seq) / 10; T1 = 0.05
    for it in range(iters):
        T = T0 * (T1 / T0) ** (it / iters)
        a = rnd.choice(syms); old = key.copy()
        if rnd.random() < 0.5:
            b = rnd.choice(syms); key[a], key[b] = key[b], key[a]
        else:
            v = rnd.randrange(1, 27)
            if injective:
                j = [s for s in syms if key[s] == v]
                if j: key[j[0]] = key[a]
            key[a] = v
        new = sc(key)
        if new >= cur or rnd.random() < math.exp((new - cur) / T): cur = new
        else: key = old
        if cur > best[0]: best = (cur, key.copy())
    return best
def text(seq, key):
    return ''.join(' ' if s == 0 else chr(64 + key[s]) for s in seq)
