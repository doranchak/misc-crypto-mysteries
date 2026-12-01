import sys, random, math
sys.path.insert(0, '.')
from solved import *
from ngram import T, score
import numpy as np
words = [w.strip().upper() for w in open('/Users/doranchak/projects/github/misc-crypto-mysteries/ajehals-hex-cipher/work/words_top12000.txt') if w.strip().isalpha()]
W = set(w for w in words[:8000] if len(w) >= 3) | {'A','I','OF','TO','IN','IS','IT','BE','AS','AT','BY','ON','OR','NO','SO','WE','HE','AN','MY','DO','GO','UP','IF','ME','US'}
def wordscore(s):
    # DP max coverage by dictionary words (len>=3), returns fraction covered
    n = len(s); best = [0] * (n + 1)
    for i in range(1, n + 1):
        best[i] = best[i - 1]
        for L in range(3, min(12, i) + 1):
            if s[i - L:i] in W: best[i] = max(best[i], best[i - L] + L)
    return best[n] / n
def dec(c, k): return c.translate(str.maketrans(A, k))
def run(c, seed, iters=30000):
    rnd = random.Random(seed); k = list(A); rnd.shuffle(k)
    def sc(kk):
        p = dec(c, ''.join(kk)); return score(p) + 40 * wordscore(p)
    cur = sc(k)
    for it in range(iters):
        t = 8 * (0.05 / 8) ** (it / iters)
        i, j = rnd.sample(range(26), 2); k[i], k[j] = k[j], k[i]
        s = sc(k)
        if s >= cur or rnd.random() < math.exp((s - cur) / t): cur = s
        else: k[i], k[j] = k[j], k[i]
    return cur, dec(c, ''.join(k))
if __name__ == '__main__':
    c = CHUNKS[1]
    out = []
    for seed in range(int(sys.argv[1]), int(sys.argv[2])):
        r = run(c, seed); out.append(r); print(round(r[0], 1), r[1], flush=True)
