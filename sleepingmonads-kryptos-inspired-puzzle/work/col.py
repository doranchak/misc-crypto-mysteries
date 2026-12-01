# Columnar transposition solver (SA over column order), plaintext written row-wise into n columns,
# read off column by column in key order. Handles incomplete last row.
import sys, random, math
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/sleepingmonads-kryptos-inspired-puzzle/work')
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/sleepingmonads-kryptos-inspired-puzzle')
from ngram import score
def col_decrypt(c, order):
    # order[k] = which column is read k-th
    n = len(order); L = len(c); rows = -(-L // n); full = L % n or n
    lens = [rows if j < full else rows - 1 for j in range(n)]
    cols = [None] * n; p = 0
    for j in order:
        cols[j] = c[p:p + lens[j]]; p += lens[j]
    return ''.join(cols[j][r] for r in range(rows) for j in range(n) if r < len(cols[j]))
def col_encrypt(pt, order):
    n = len(order)
    return ''.join(pt[j::n] for j in order)
def solve(c, n, iters=20000, restarts=5, seed=0, fn=col_decrypt):
    rnd = random.Random(seed); best = None
    for r in range(restarts):
        o = list(range(n)); rnd.shuffle(o)
        cur = score(fn(c, o))
        for it in range(iters):
            t = 2.0 * (0.02 / 2.0) ** (it / iters)
            o2 = o[:]
            m = rnd.random()
            i, j = rnd.sample(range(n), 2)
            if m < 0.5: o2[i], o2[j] = o2[j], o2[i]
            elif m < 0.8:
                x = o2.pop(i); o2.insert(j, x)
            else:
                k = rnd.randrange(1, n); o2 = o2[k:] + o2[:k]
            s = score(fn(c, o2))
            if s >= cur or rnd.random() < math.exp((s - cur) / t): o, cur = o2, s
        if best is None or cur > best[0]: best = (cur, o[:], fn(c, o))
    return best
if __name__ == '__main__':
    from data import CHUNKS
    ci = int(sys.argv[1]); lo, hi = int(sys.argv[2]), int(sys.argv[3])
    c = CHUNKS[ci]
    for n in range(lo, hi + 1):
        b = solve(c, n, iters=6000 + 600 * n, restarts=3)
        print(n, round(b[0], 2), b[1], b[2][:100], flush=True)

def alt_decrypt(c, order, start_rev=False):
    # columns read in key order, alternately top-down / bottom-up
    n = len(order); L = len(c); rows = -(-L // n); full = L % n or n
    lens = [rows if j < full else rows - 1 for j in range(n)]
    cols = [None] * n; p = 0
    for k, j in enumerate(order):
        seg = c[p:p + lens[j]]; p += lens[j]
        if (k % 2 == 1) != start_rev: seg = seg[::-1]
        cols[j] = seg
    return ''.join(cols[j][r] for r in range(rows) for j in range(n) if r < len(cols[j]))
def alt_decrypt2(c, order): return alt_decrypt(c, order, True)
