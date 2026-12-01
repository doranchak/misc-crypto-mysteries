import sys, random, math
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/sleepingmonads-kryptos-inspired-puzzle/work')
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/sleepingmonads-kryptos-inspired-puzzle')
from ngram import score
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def dec(c, key): return c.translate(str.maketrans(A, key))
def solve(c, iters=40000, restarts=20, seed=1):
    rnd = random.Random(seed)
    best = (-1e9, None)
    for r in range(restarts):
        k = list(A); rnd.shuffle(k)
        cur = score(dec(c, ''.join(k)))
        t = 20.0
        for it in range(iters):
            t = 20.0 * (0.05/20.0) ** (it/iters)
            i, j = rnd.sample(range(26), 2)
            k[i], k[j] = k[j], k[i]
            s = score(dec(c, ''.join(k)))
            if s >= cur or rnd.random() < math.exp((s-cur)*len(c)/t/10):
                cur = s
            else:
                k[i], k[j] = k[j], k[i]
        if cur > best[0]: best = (cur, ''.join(k))
        print(r, round(cur,2), dec(c, ''.join(k)), flush=True)
    return best
if __name__ == '__main__':
    from data import CHUNKS
    c = CHUNKS[int(sys.argv[1])]
    print(solve(c, restarts=int(sys.argv[2]) if len(sys.argv)>2 else 10))
