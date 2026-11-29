"""Smoothed interpolated 4-gram LM + fast vectorized SA substitution solver (injective or homophonic)."""
import numpy as np, math, random, re, collections
from lmsolve import load_corpus, parse

class SLM:
    def __init__(self, text, alpha, lam=(0.4, 0.3, 0.2, 0.1)):
        self.alpha = alpha; V = len(alpha) + 1; self.V = V
        idx = {c: i + 1 for i, c in enumerate(alpha)}; idx[' '] = 0; self.idx = idx
        s = np.array([idx[c] for c in text], dtype=np.int64)
        def counts(k):
            ids = np.zeros(len(s) - k + 1, dtype=np.int64)
            for j in range(k): ids = ids * V + s[j:len(s) - k + 1 + j]
            return np.bincount(ids, minlength=V ** k).astype(np.float64).reshape((V,) * k)
        c1, c2, c3, c4 = (counts(k) for k in (1, 2, 3, 4))
        p1 = (c1 + 1) / (c1.sum() + V)
        def cond(c):
            d = c.sum(axis=-1, keepdims=True); return np.where(d > 0, c / np.maximum(d, 1), 1.0 / V)
        p2, p3, p4 = cond(c2), cond(c3), cond(c4)
        l4, l3, l2, l1 = lam
        P = l4 * p4 + l3 * p3[None] + l2 * p2[None, None] + l1 * p1[None, None, None]
        self.lp = np.log(P).ravel()
    def score(self, ids):
        V = self.V; a = np.concatenate([[0, 0, 0], ids, [0]])
        k = ((a[:-3] * V + a[1:-2]) * V + a[2:-1]) * V + a[3:]
        return float(self.lp[k].sum())

def anneal(lm, words, iters, rnd, homo=False, pins=None, T0=1.5, T1=0.02):
    classes = sorted({g for w in words for g in w}); ci = {c: i for i, c in enumerate(classes)}
    seq = []; 
    for w in words: seq += [ci[g] for g in w] + [-1]
    seq = np.array(seq[:-1]); sp = seq < 0
    L = len(lm.alpha); C = len(classes)
    pins = {ci[c]: lm.alpha.index(v) + 1 for c, v in (pins or {}).items() if c in ci}
    free = [i for i in range(C) if i not in pins]
    if homo:
        key = np.array([rnd.randrange(L) + 1 for _ in range(C)])
    else:
        perm = list(range(1, L + 1)); rnd.shuffle(perm)
        key = np.array([perm[i % L] for i in range(C)])
    for i, v in pins.items():
        if not homo:
            j = np.where(key == v)[0]
            if len(j): key[j[0]] = key[i]
        key[i] = v
    def sc(k):
        ids = np.where(sp, 0, k[np.where(sp, 0, seq)]); return lm.score(ids)
    cur = sc(key); best = cur; bk = key.copy()
    for it in range(iters):
        T = T0 * (T1 / T0) ** (it / iters)
        a = rnd.choice(free); old = key.copy()
        if homo or rnd.random() < 0.35:
            v = rnd.randrange(L) + 1
            if not homo:
                j = np.where(key == v)[0]
                if len(j):
                    if j[0] in pins: continue
                    key[j[0]] = key[a]
            key[a] = v
        else:
            b = rnd.choice(free); key[a], key[b] = key[b], key[a]
        new = sc(key)
        if new >= cur or rnd.random() < math.exp((new - cur) / T): cur = new
        else: key = old
        if cur > best: best = cur; bk = key.copy()
    return best, {c: lm.alpha[bk[ci[c]] - 1] for c in classes}

def decode(words, key): return ' '.join(''.join(key[g] for g in w) for w in words)
