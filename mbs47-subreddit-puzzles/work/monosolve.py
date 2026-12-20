"""monosolve.py: simulated-annealing monoalphabetic substitution solver.
Score = quadgram log-prob over letters (word gaps ignored) + bonus for dictionary words where the ciphertext has word gaps.
usage: monosolve.py "CIPHERTEXT" [restarts]"""
import sys, random, math, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import Q, letters

WORDS = {}
for ln in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'count_1w_top50k.txt')):
    w, c = ln.split()
    WORDS[w.upper()] = math.log(int(c))
TOPW = {w for w, v in sorted(WORDS.items(), key=lambda x: -x[1])[:20000]}

def score(ct_idx, words_idx, key, wb):
    p = key[ct_idx]
    s = float(Q[p[:-3], p[1:-2], p[2:-1], p[3:]].sum())
    if wb:
        bonus = 0.0
        for w in words_idx:
            ww = ''.join(chr(65 + key[i]) for i in w)
            if ww in TOPW and (len(ww) > 1 or ww in ('A', 'I')): bonus += 2.0 * len(ww)
        s += wb * bonus
    return s

def solve(ct, restarts=20, iters=6000, wb=1.0, seed=0):
    rnd = random.Random(seed)
    t = letters(ct)
    ct_idx = np.frombuffer(t.encode(), dtype=np.uint8) - 65
    words_idx = [np.frombuffer(w.encode(), dtype=np.uint8) - 65 for w in re.findall('[A-Z]+', ct.upper())]
    best = (-1e9, None)
    T0 = 0.12 * len(t) / 10
    for r in range(restarts):
        key = np.arange(26); rnd.shuffle(key); key = np.array(key)
        cur = score(ct_idx, words_idx, key, wb)
        for it in range(iters):
            T = T0 * (1 - it / iters) + 0.01
            a, b = rnd.sample(range(26), 2)
            key[a], key[b] = key[b], key[a]
            s = score(ct_idx, words_idx, key, wb)
            if s >= cur or rnd.random() < math.exp((s - cur) / T):
                cur = s
            else:
                key[a], key[b] = key[b], key[a]
        if cur > best[0]: best = (cur, key.copy())
    key = best[1]
    dec = ''.join(chr(65 + key[ord(c) - 65]) if 'A' <= c <= 'Z' else c for c in ct.upper())
    return best[0] / max(1, len(t) - 3), dec, key

if __name__ == '__main__':
    ct = sys.argv[1]
    s, dec, key = solve(ct, int(sys.argv[2]) if len(sys.argv) > 2 else 20)
    print(round(s, 3)); print(dec)
    print('key c->p:', ' '.join('%s%s' % (chr(65 + i), chr(65 + key[i])) for i in range(26) if chr(65 + i) in ct.upper()))
