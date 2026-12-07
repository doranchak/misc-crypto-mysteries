"""T3: best English reading of an 18-letter string when k letters may be wrong (cipher slips).
Unigram-word DP with a slip budget, N-best per budget, rescored with the 5-gram + word-bigram scorer.
Usage as module: decode(text, kmax) -> {k: (score, segmented)}"""
import sys, os, json, random, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from z408lib import *
import lm
OK1 = {'A', 'I'}
_W = []
for line in open(lm.DICT):
    w, lp = line.split('\t')
    if len(w) > 18 or (len(w) == 1 and w not in OK1): continue
    _W.append((w, float(lp)))
WORDS = [w for w, _ in _W]; LP = np.array([lp for _, lp in _W])
LEN = np.array([len(w) for w in WORDS])
ARR = np.full((len(WORDS), 18), 26, dtype=np.int8)
for i, w in enumerate(WORDS):
    ARR[i, :len(w)] = [ord(c) - 65 for c in w]
TOPW = 120; BEAM = 25
def decode(text, kmax=6, nbest=40, tail=True):
    n = len(text); t = np.array([ord(c) - 65 for c in text], dtype=np.int8)
    # candidates per start: (m, list of (lp, word))
    cands = {}
    for i in range(n):
        ok = LEN <= n - i
        tt = np.full(18, 27, dtype=np.int8); tt[:n - i] = t[i:]
        mis = ((ARR != tt) & (ARR != 26)).sum(axis=1)
        for m in range(kmax + 1):
            sel = np.where(ok & (mis == m))[0]
            if len(sel):
                top = sel[np.argsort(-LP[sel])[:TOPW]]
                cands[(i, m)] = [(LP[j], WORDS[j]) for j in top]
        if tail and i > 0:   # last word may be cut off by the end of the grid (prefix of a longer word)
            pre = ARR[:, :n - i]
            mis2 = (pre != t[i:]).sum(axis=1)
            for m in range(kmax + 1):
                sel = np.where((LEN > n - i) & (mis2 == m))[0]
                if len(sel):
                    top = sel[np.argsort(-LP[sel])[:TOPW // 2]]
                    cands[(i, m, 'tail')] = [(LP[j], WORDS[j][:n - i]) for j in top]
    # beam DP: state (pos, k) -> list of (lp, words)
    st = collections.defaultdict(list); st[(0, 0)] = [(0.0, ())]
    for i in range(n):
        for k in range(kmax + 1):
            cur = st.get((i, k))
            if not cur: continue
            cur.sort(key=lambda x: -x[0]); cur = cur[:BEAM]
            for m in range(kmax - k + 1):
                for lpw, w in cands.get((i, m), []) + cands.get((i, m, 'tail'), []):
                    j = i + len(w)
                    for lp0, ws in cur:
                        st[(j, k + m)].append((lp0 + lpw, ws + (w,)))
    out = {}
    for k in range(kmax + 1):
        fin = sorted(st.get((n, k), []), key=lambda x: -x[0])[:nbest]
        if not fin: continue
        texts = [''.join(ws) for _, ws in fin]
        sc = lm.score(texts)
        b = max(range(len(fin)), key=lambda q: sc[q][0])
        out[k] = (sc[b][0], sc[b][3], texts[b])
    # make the curve monotone in the budget (budget k = at most k slips)
    best = None; mono = {}
    for k in range(kmax + 1):
        if k in out and (best is None or out[k][0] > best[0]): best = out[k]
        if best: mono[k] = best
    return mono
if __name__ == '__main__':
    kmax = 6
    for txt in (LASTP, LASTP[1:]):
        r = decode(txt, kmax)
        for k, v in r.items():
            diff = ''.join('.' if a == b else b for a, b in zip(txt, v[2]))
            print(len(txt), k, round(v[0], 1), v[1], diff)
