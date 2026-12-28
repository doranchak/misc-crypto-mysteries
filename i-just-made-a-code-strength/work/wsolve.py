"""Word-aware homophonic SA solver for symbol-word lists (one symbol -> one letter, many-to-one).

Word log-prob = log(0.85*P_dict + 0.15*P_char5), P_dict from Norvig count_1w (top 80k alpha words),
(count_1w.txt is not stored here: download https://norvig.com/ngrams/count_1w.txt into work/ to rerun.)
P_char5 = interpolated char 5-gram over frequency-weighted word types (with word boundaries).
Usage as module: build_lm(path) ; solve(words, lm, iters, seed) -> (score, key).
"""
import math, random, collections, numpy as np
A = 'abcdefghijklmnopqrstuvwxyz'
class LM:
    def __init__(self, path, topn=80000, keep1=False):
        cnt = {}
        for i, ln in enumerate(open(path)):
            w, c = ln.split('\t')
            if w.isalpha() and w.isascii():
                cnt[w] = int(c)
            if len(cnt) >= topn: break
        # one-letter words: only a, i (others are noise in web counts)
        for k in list(cnt):
            if len(k) == 1 and k not in ('a', 'i') and not keep1: del cnt[k]
        tot = sum(cnt.values()); self.pd = {w: c/tot for w, c in cnt.items()}
        # char 5-gram with boundaries ^ $, weights = count^0.5
        N = 5; self.N = N
        self.ng = [collections.Counter() for _ in range(N+1)]
        for w, c in cnt.items():
            wt = c ** 0.5; s = '^'*(N-1) + w + '$'
            for i in range(N-1, len(s)):
                for k in range(1, N+1):
                    self.ng[k][s[i-k+1:i+1]] += wt
        self.ctx = [collections.Counter() for _ in range(N+1)]
        for k in range(1, N+1):
            for g, v in self.ng[k].items(): self.ctx[k][g[:-1]] += v
        self.lam = [0, 0.05, 0.1, 0.2, 0.3, 0.35]
        self.cache = {}
    def pchar(self, w):
        s = '^'*(self.N-1) + w + '$'; lp = 0.0
        for i in range(self.N-1, len(s)):
            p = 1e-6
            for k in range(1, self.N+1):
                g = s[i-k+1:i+1]; c = self.ctx[k].get(g[:-1], 0)
                if c: p += self.lam[k] * self.ng[k].get(g, 0) / c
            lp += math.log(p)
        return math.exp(lp)
    def lpchar(self, w):
        s = '^'*(self.N-1) + w + '$'; lp = 0.0
        for i in range(self.N-1, len(s)):
            p = 1e-6
            for k in range(1, self.N+1):
                g = s[i-k+1:i+1]; c = self.ctx[k].get(g[:-1], 0)
                if c: p += self.lam[k] * self.ng[k].get(g, 0) / c
            lp += math.log(p)
        return lp
    def wlp(self, w):
        v = self.cache.get(w)
        if v is None:
            v = math.log(0.85*self.pd.get(w, 0.0) + 0.15*self.pchar(w) + 1e-30); self.cache[w] = v
        return v
def solve(words, lm, iters=60000, seed=0, t0=None, t1=0.05, homo=True, fixed=None, allowed=None):
    rnd = random.Random(seed)
    syms = sorted({s for w in words for s in w}); si = {s: i for i, s in enumerate(syms)}
    W = [[si[s] for s in w] for w in words]
    occ = collections.defaultdict(list)
    for j, w in enumerate(W):
        for s in set(w): occ[s].append(j)
    freq = 'etaoinshrdlcumwfgypbvkjxqz'
    key = [A.index(freq[i % 26]) for i in range(len(syms))]
    rnd.shuffle(key)
    fixed = fixed or {}
    for s, l in fixed.items():
        if s in si: key[si[s]] = A.index(l)
    free = [i for i in range(len(syms)) if syms[i] not in fixed]
    allow = [[A.index(c) for c in (allowed or {}).get(syms[i], A)] for i in range(len(syms))]
    for i in free:
        if key[i] not in allow[i]: key[i] = rnd.choice(allow[i])
    def wscore(j): return lm.wlp(''.join(A[key[s]] for s in W[j]))
    ws = [wscore(j) for j in range(len(W))]; cur = sum(ws)
    if t0 is None: t0 = 0.12 * sum(len(w) for w in W) / 10
    best = (cur, list(key))
    for it in range(iters):
        T = t0 * (t1/t0) ** (it/iters)
        a = rnd.choice(free)
        if homo and rnd.random() < 0.6:
            old = key[a]; key[a] = rnd.choice(allow[a])
            if key[a] == old: continue
            aff = occ[a]; new = {j: wscore(j) for j in aff}
            d = sum(new[j] - ws[j] for j in aff)
            if d >= 0 or rnd.random() < math.exp(d/T):
                for j in aff: ws[j] = new[j]
                cur += d
            else: key[a] = old
        else:
            b = rnd.choice(free)
            if key[a] == key[b] or key[b] not in allow[a] or key[a] not in allow[b]: continue
            key[a], key[b] = key[b], key[a]
            aff = set(occ[a]) | set(occ[b]); new = {j: wscore(j) for j in aff}
            d = sum(new[j] - ws[j] for j in aff)
            if d >= 0 or rnd.random() < math.exp(d/T):
                for j in aff: ws[j] = new[j]
                cur += d
            else: key[a], key[b] = key[b], key[a]
        if cur > best[0]: best = (cur, list(key))
    k = {syms[i]: A[best[1][i]] for i in range(len(syms))}
    return best[0], k
def decode(words, k): return ' '.join(''.join(k[s] for s in w) for w in words)
