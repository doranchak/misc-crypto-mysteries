# SA solver for Quagmire I-IV with period p.
# Encryption model: c = C[(P.index(p) + s_i) % 26]
#  Q1: P keyed, C straight; Q2: P straight, C keyed; Q3: P=C keyed; Q4: P, C both keyed independently
import sys, random, math
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/sleepingmonads-kryptos-inspired-puzzle/work')
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/sleepingmonads-kryptos-inspired-puzzle')
from ngram import score
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def decrypt(c, P, C, sh):
    p = len(sh)
    return ''.join(P[(C.index(ch) - sh[i % p]) % 26] for i, ch in enumerate(c))
def solve(c, per, typ, iters=60000, restarts=10, seed=0):
    rnd = random.Random(seed)
    best = None
    for r in range(restarts):
        P = list(A); C = list(A)
        if typ in (1, 3, 4): rnd.shuffle(P)
        if typ in (2, 4): rnd.shuffle(C)
        if typ == 3: C = P
        sh = [rnd.randrange(26) for _ in range(per)]
        def sc(): return score(decrypt(c, ''.join(P), ''.join(C), sh))
        cur = sc()
        for it in range(iters):
            t = 3.0 * (0.03 / 3.0) ** (it / iters)
            mv = rnd.random()
            if mv < 0.15:
                k = rnd.randrange(per); old = sh[k]; sh[k] = rnd.randrange(26)
                s = sc()
                if s >= cur or rnd.random() < math.exp((s - cur) / t): cur = s
                else: sh[k] = old
            else:
                if typ == 1 or typ == 3: X = P
                elif typ == 2: X = C
                else: X = P if rnd.random() < 0.5 else C
                i, j = rnd.sample(range(26), 2)
                X[i], X[j] = X[j], X[i]
                s = sc()
                if s >= cur or rnd.random() < math.exp((s - cur) / t): cur = s
                else: X[i], X[j] = X[j], X[i]
        out = decrypt(c, ''.join(P), ''.join(C), sh)
        print(r, typ, round(cur, 2), ''.join(P), ''.join(C), sh, out[:90], flush=True)
        if best is None or cur > best[0]: best = (cur, ''.join(P), ''.join(C), list(sh), out)
    return best
if __name__ == '__main__':
    from data import CHUNKS
    ci, per, typ = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    b = solve(CHUNKS[ci], per, typ, iters=int(sys.argv[4]) if len(sys.argv) > 4 else 60000, restarts=int(sys.argv[5]) if len(sys.argv) > 5 else 6)
    print('BEST', b)
