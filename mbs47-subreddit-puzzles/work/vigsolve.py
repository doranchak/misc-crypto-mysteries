"""vigsolve.py: periodic Vigenere / Beaufort / Variant key search by coordinate ascent on quadgram score
(periods 1..maxp, random restarts).  Spaces/punctuation are skipped (key advances on letters only).
usage: vigsolve.py "CIPHERTEXT" [maxp] [restarts]"""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import Q, letters, vig
if os.environ.get('QUAD'): Q = np.fromfile(os.environ['QUAD'], dtype=np.float32).reshape(26, 26, 26, 26)
def solve(ct, maxp=10, restarts=12, seed=0):
    rnd = random.Random(seed)
    t = np.frombuffer(letters(ct).encode(), dtype=np.uint8) - 65
    n = len(t); out = []
    for mode in ('vig', 'beau', 'var'):
        for p in range(1, maxp + 1):
            best = (-1e9, None)
            for r in range(restarts):
                key = [rnd.randrange(26) for _ in range(p)]
                def dec(key):
                    k = np.array([key[i % p] for i in range(n)])
                    return {'vig': (t - k) % 26, 'beau': (k - t) % 26, 'var': (t + k) % 26}[mode]
                def sc(key):
                    d = dec(key); return float(Q[d[:-3], d[1:-2], d[2:-1], d[3:]].mean())
                cur = sc(key); improved = True
                while improved:
                    improved = False
                    for i in range(p):
                        bk, bs = key[i], cur
                        for s in range(26):
                            key[i] = s; v = sc(key)
                            if v > bs: bs, bk = v, s
                        key[i] = bk
                        if bs > cur + 1e-9: cur = bs; improved = True
                if cur > best[0]: best = (cur, key[:])
            out.append((best[0], mode, p, ''.join(chr(65 + k) for k in best[1])))
    return out
if __name__ == '__main__':
    ct = sys.argv[1]; maxp = int(sys.argv[2]) if len(sys.argv) > 2 else 10; R = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    res = solve(ct, maxp, R)
    res.sort(reverse=True)
    for s, mode, p, key in res[:8]:
        print('%.2f %s p=%d key=%s' % (s, mode, p, key))
