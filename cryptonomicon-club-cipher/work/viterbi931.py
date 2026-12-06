"""Exact Viterbi over the 931-letter periodic key (state = last 4 key letters).
Score = 5-gram(key) + 5-gram of each plaintext pass that the key column covers.
Writes plaintext to results/; the key itself (song lyrics) goes to a path given
on the command line and is never printed."""
import sys, os, numpy as np, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import A, ngram, letters
PER = 931
L = letters(); c = np.array([A.index(x) for x in L]); N = len(c)
g5 = ngram(5).astype(np.float32)
kw = float(os.environ.get('KW', '1.0'))
streams = [c[s:s + PER] for s in range(0, N, PER)]
ar = np.arange(26)
S4 = 26 ** 4
W = 26 ** np.arange(4, -1, -1)
kidx = sum(np.ix_(ar, ar, ar, ar, ar)[t] * W[t] for t in range(5)).ravel()
def stepw(j):
    w = kw * g5[kidx]
    for st in streams:
        if j < len(st):
            cc = st[j - 4:j + 1]
            ax = np.ix_(*([ar] * 5))
            pidx = sum(((cc[t] - ax[t]) % 26) * W[t] for t in range(5))
            w = w + g5[pidx.ravel()]
    return w.reshape(26, S4)  # [k0, k1k2k3k4]
# init score for first 4 key letters with 4-grams
g4 = ngram(4).astype(np.float32)
ax4 = np.ix_(ar, ar, ar, ar); W4 = 26 ** np.arange(3, -1, -1)
score = kw * g4[sum(ax4[t] * W4[t] for t in range(4)).ravel()]
for st in streams:
    cc = st[:4]; score = score + g4[sum(((cc[t] - ax4[t]) % 26) * W4[t] for t in range(4)).ravel()]
bp = np.zeros((PER, S4), np.uint8)
t0 = time.time()
for j in range(4, PER):
    w = stepw(j)
    old = score.reshape(26, 26 ** 3)  # [k0, k1k2k3]
    cand = old[:, :, None] + w.reshape(26, 26 ** 3, 26)  # new state = k1k2k3 * 26 + k4
    b = np.argmax(cand, 0)
    score = np.take_along_axis(cand, b[None], 0)[0].ravel()
    bp[j] = b.ravel()
s = int(np.argmax(score))
key = [0] * PER
st4 = [(s // 26 ** (3 - t)) % 26 for t in range(4)]
key[PER - 4:] = st4
for j in range(PER - 1, 3, -1):
    k0 = int(bp[j][s]); 
    s = k0 * 26 ** 3 + s // 26
    key[j - 4] = k0
# s now = state at j=3 -> letters 0..3 handled by loop (key[j-4])
fullkey = np.array([key[i % PER] for i in range(N)])
pt = ''.join(A[x] for x in (c - fullkey) % 26)
os.makedirs(os.path.join(os.path.dirname(__file__), '..', 'results'), exist_ok=True)
open(sys.argv[1], 'w').write(pt)
open(sys.argv[2], 'w').write(''.join(A[x] for x in key))
print('done', round(time.time() - t0), 's')
