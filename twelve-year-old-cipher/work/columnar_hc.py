"""Hill-climb keyed columnar transposition (complete or irregular) on the Caesar-shifted ciphertext."""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
def col_decrypt(s, key):
    n = len(s); k = len(key); h, extra = divmod(n, k)
    heights = [h + (1 if c < extra else 0) for c in range(k)]
    cols = [None] * k; pos = 0
    for c in key:  # read columns in key order
        cols[c] = s[pos:pos + heights[c]]; pos += heights[c]
    return ''.join(cols[c][r] for r in range(h + 1) for c in range(k) if r < heights[c])
def col_encrypt(s, key):
    n = len(s); k = len(key)
    return ''.join(s[c::k] for c in key)
def hc(s, k, fn, iters=4000, restarts=6):
    best_all = (-1, None)
    for _ in range(restarts):
        key = list(range(k)); random.shuffle(key)
        cur = score(fn(s, key))
        for it in range(iters):
            nk = key[:]
            if random.random() < 0.5:
                i, j = random.sample(range(k), 2); nk[i], nk[j] = nk[j], nk[i]
            else:
                i, j = sorted(random.sample(range(k), 2)); seg = nk[i:j + 1]; nk[i:j + 1] = seg[::-1] if random.random() < .5 else seg[1:] + seg[:1]
            sc = score(fn(s, nk))
            if sc >= cur: key, cur = nk, sc
        if cur > best_all[0]: best_all = (cur, key)
    return best_all
random.seed(1)
which = sys.argv[1] if len(sys.argv) > 1 else '1'
sh = {'1': 9, '2': 12, '3': 12}[which]
s = caesar(CT[which], sh)
for k in range(3, 26):
    a = hc(s, k, col_decrypt, iters=1500, restarts=3)
    b = hc(s, k, col_encrypt, iters=1500, restarts=3)
    print(which, k, 'dec %.1f' % a[0], 'enc %.1f' % b[0], flush=True)
