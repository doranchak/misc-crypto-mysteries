"""Word-pattern solver for H14: the 9 non-letter glyphs are word breaks and the letter
glyphs form a one-to-one (simple) substitution. Enumerates every dictionary-consistent
reading (top 20k words + Zodiac's own words), ranks by the word-bigram model."""
import os, re, random, numpy as np
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
C = os.path.join(HERE, 'cache')
_W = None


def load():
    global _W
    if _W:
        return _W
    words, ulp = [], []
    for l in open(os.path.join(C, 'dict2.txt')):
        w, u, b = l.split('\t'); words.append(w); ulp.append(float(u))
    wid = {w: i for i, w in enumerate(words)}
    m = np.memmap(os.path.join(C, 'bigram.idx'), dtype='<u4', mode='r')
    nw = int(m[0]); off = m[1:nw + 2]; nb = int(off[-1])
    w2 = m[nw + 2: nw + 2 + nb]
    lp = np.frombuffer(m[nw + 2 + nb: nw + 2 + 2 * nb].tobytes(), dtype='<f4')
    zw = set(open(os.path.join(C, 'zodiac_words.txt')).read().split())
    order = sorted(range(len(words)), key=lambda i: -ulp[i])
    vocab = set(words[i] for i in order[:20000]) | (zw & set(words))
    _W = dict(words=words, ulp=ulp, wid=wid, off=off, w2=w2, lp=lp, vocab=vocab, zw=zw)
    return _W


def bigram(a, b):
    W = load()
    if a is None:
        return W['ulp'][b]
    lo, hi = int(W['off'][a]), int(W['off'][a + 1])
    j = lo + int(np.searchsorted(W['w2'][lo:hi], b))
    if j < hi and int(W['w2'][j]) == b:
        return float(W['lp'][j])
    return W['ulp'][b] + np.log(0.1)


def pattern(s):
    m = {}
    return tuple(m.setdefault(c, len(m)) for c in s)


def solve_words(gwords, beam=300, cap=500_000, tlimit=20.0):
    import time
    W = load()
    bypat = defaultdict(list)
    for w in W['vocab']:
        bypat[(len(w), pattern(w))].append(w)
    cands = [bypat.get((len(g), pattern(g)), []) for g in gwords]
    if any(not c for c in cands):
        return []
    pairs = [[tuple(zip(g, w)) for w in cands[i]] for i, g in enumerate(gwords)]
    # count all consistent readings (DFS, most-constrained word first, capped)
    order = sorted(range(len(gwords)), key=lambda i: (len(cands[i]), -len(set(gwords[i]))))
    count = [0]; t0 = time.time(); capped = [False]

    def dfs(k, g2l, l2g):
        if count[0] >= cap or time.time() - t0 > tlimit:
            capped[0] = True; return
        if k == len(order):
            count[0] += 1; return
        i = order[k]
        for pr in pairs[i]:
            add = []; ok = True
            for gc, lc in pr:
                a = g2l.get(gc)
                if a is None:
                    if lc in l2g:
                        ok = False; break
                    g2l[gc] = lc; l2g[lc] = gc; add.append((gc, lc))
                elif a != lc:
                    ok = False; break
            if ok:
                dfs(k + 1, g2l, l2g)
            for gc, lc in add:
                del g2l[gc]; del l2g[lc]
    dfs(0, {}, {})
    # left-to-right beam search with bigram scores
    states = [(0.0, None, (), {}, {})]
    for i, g in enumerate(gwords):
        nxt = []
        for sc, prev, ws, g2l, l2g in states:
            for w, pr in zip(cands[i], pairs[i]):
                ok = True; new = []
                for gc, lc in pr:
                    a = g2l.get(gc)
                    if a is None:
                        b = l2g.get(lc)
                        if b is not None and b != gc:
                            ok = False; break
                        new.append((gc, lc))
                    elif a != lc:
                        ok = False; break
                if not ok:
                    continue
                n1 = dict(g2l); n2 = dict(l2g)
                bad = False
                for gc, lc in new:
                    if n1.get(gc, lc) != lc or n2.get(lc, gc) != gc:
                        bad = True; break
                    n1[gc] = lc; n2[lc] = gc
                if bad:
                    continue
                wi = W['wid'][w]
                nxt.append((sc + bigram(prev, wi), wi, ws + (w,), n1, n2))
        nxt.sort(key=lambda x: -x[0])
        states = nxt[:beam]
    out = []
    for sc, _, ws, _, _ in states[:30]:
        out.append({'total': sc, 'ng': 0.0, 'ws': sc / sum(map(len, ws)), 'pt': ''.join(ws), 'seg': ' '.join(ws),
                    'nsol': count[0], 'nsol_capped': capped[0]})
    return out


def plant_words(R, nwords=8, lo=20, hi=24):
    W = load()
    txt = open(os.path.join(HERE, '..', 'data', 'zodiac-letters-combined.txt')).read().upper()
    toks = re.findall(r"[A-Z]+", txt)
    for _ in range(500):
        i = R.randrange(len(toks) - nwords)
        ws = toks[i:i + nwords]
        n = sum(map(len, ws))
        if not (lo <= n <= hi) or not all(w in W['vocab'] for w in ws):
            continue
        perm = list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'); R.shuffle(perm)
        sub = {chr(65 + k): perm[k].lower() for k in range(26)}
        return ''.join(ws), [''.join(sub[c] for c in w) for w in ws], ws
    return None


def words_score(ws):
    W = load(); sc = 0.0; prev = None
    for w in ws:
        wi = W['wid'][w]; sc += bigram(prev, wi); prev = wi
    return sc
