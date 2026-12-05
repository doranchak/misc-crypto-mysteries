"""Build F5zq.npy: AZdecrypt English 5-gram table with Z/Q filler runs scored like text.
5-grams that are only Z/Q, or letters followed/preceded by a Z+Q* run, get a good score so the
filler-tagged plaintext (e.g. SAIDHIMTOTHESEAZZZZZQQQSTRANGER) scores like normal English."""
import sys, re, itertools; sys.path.insert(0, '.')
from common import *
F = F5.copy(); n = 26**5; idx = np.arange(n)
d = [(idx // 26**(4 - t)) % 26 for t in range(5)]
code = np.zeros(n, dtype=np.int64)
for t in range(5):
    code = code * 3 + np.where(d[t] == 25, 1, np.where(d[t] == 16, 2, 0))
val = np.zeros(3**5, dtype=bool)
for pat in itertools.product('LZQ', repeat=5):
    s = ''.join(pat); c = 0
    for ch in s: c = c * 3 + 'LZQ'.index(ch)
    val[c] = ('Z' in s or 'Q' in s) and bool(re.fullmatch(r'L*Z+Q*L*', s) or re.fullmatch(r'Z*Q+L*', s))
nL = sum(((d[t] != 25) & (d[t] != 16)).astype(int) for t in range(5))
m = val[code]
F[m & (nL == 0)] = 160
F[m & (nL > 0)] = np.maximum(F[m & (nL > 0)], 135)
np.save('F5zq.npy', F); print('wrote F5zq.npy')
