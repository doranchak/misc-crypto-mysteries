import sys, random, math
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/sleepingmonads-kryptos-inspired-puzzle/work')
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/sleepingmonads-kryptos-inspired-puzzle')
from ngram import score
def dec(c, order, longset):
    n = len(order); L = len(c); short = L // n
    lens = [short + (1 if j in longset else 0) for j in range(n)]
    cols = [None] * n; p = 0
    for j in order:
        cols[j] = c[p:p + lens[j]]; p += lens[j]
    rows = max(lens)
    return ''.join(cols[j][r] for r in range(rows) for j in range(n) if r < len(cols[j]))
def solve(c, n, iters=40000, restarts=4, seed=0):
    rnd = random.Random(seed); best = None
    nl = len(c) % n
    for r in range(restarts):
        o = list(range(n)); rnd.shuffle(o)
        ls = set(rnd.sample(range(n), nl))
        cur = score(dec(c, o, ls))
        for it in range(iters):
            t = 2.0 * (0.02 / 2.0) ** (it / iters)
            o2 = o[:]; ls2 = set(ls)
            m = rnd.random()
            if m < 0.25 and 0 < nl < n:
                a = rnd.choice(sorted(ls2)); b = rnd.choice([x for x in range(n) if x not in ls2])
                ls2.remove(a); ls2.add(b)
            else:
                i, j = rnd.sample(range(n), 2)
                if m < 0.6: o2[i], o2[j] = o2[j], o2[i]
                else:
                    x = o2.pop(i); o2.insert(j, x)
            s = score(dec(c, o2, ls2))
            if s >= cur or rnd.random() < math.exp((s - cur) / t): o, ls, cur = o2, ls2, s
        if best is None or cur > best[0]: best = (cur, o[:], sorted(ls), dec(c, o, ls))
    return best
if __name__ == '__main__':
    from data import CHUNKS
    c = CHUNKS[int(sys.argv[1])]
    for n in map(int, sys.argv[2].split(',')):
        b = solve(c, n, iters=int(sys.argv[3]), restarts=4)
        print(n, round(b[0], 2), b[1], b[2]); print(b[3], flush=True)
