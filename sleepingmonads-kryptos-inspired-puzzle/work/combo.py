import sys
sys.path.insert(0, '.')
from solved import *
from col import col_decrypt, col_encrypt, solve
c = CHUNKS[5]; N = len(c)
k5 = [2, 5, 3, 7, 4, 6, 0, 1]
def unskip(t, d): return ''.join(t[(d * i) % len(t)] for i in range(len(t)))
def order(w): return sorted(range(len(w)), key=lambda i: (w[i], i))
known = {
 'k5dec': lambda t: col_decrypt(t, k5), 'k5enc': lambda t: col_encrypt(t, k5),
 'tempus': lambda t: col_decrypt(t, order('TEMPUS')), 'time': lambda t: col_decrypt(t, order('TIME')),
}
which = sys.argv[1]; pos = sys.argv[2]
kf = known[which]
if pos == 'after': fn = lambda t, o: kf(col_decrypt(t, o))
else: fn = lambda t, o: col_decrypt(kf(t), o)
for n in range(int(sys.argv[3]), int(sys.argv[4]) + 1):
    b = solve(c, n, iters=6000 + 500 * n, restarts=3, fn=fn, seed=n)
    print(which, pos, n, round(b[0], 1), b[1], b[2][:90], flush=True)
