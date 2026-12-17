"""Recency-rank (move-to-front) test.
If the cipher is a deck where the card at plaintext-index p is output and moved
to the front (MTF decode), then for every repeated ciphertext symbol the plaintext
index = number of distinct symbols since its last occurrence (its MTF rank).
Compare the rank distribution of the eye messages with random sequences that
share the eye messages' no-doubles property."""
import sys, random, collections, math
sys.path.insert(0, '.')
from noita import load, NAMES
M = load()

def ranks(seq):
    out = []
    for t, x in enumerate(seq):
        try:
            s = max(i for i in range(t) if seq[i] == x)
        except ValueError:
            continue
        out.append(len(set(seq[s+1:t])))
    return out

def summary(rs):
    c = collections.Counter(rs)
    n = len(rs)
    top = sum(v for _, v in c.most_common(5)) / n
    H = -sum(v/n*math.log2(v/n) for v in c.values())
    return n, max(rs), top, H, c

def rand_nodouble(L):
    s = [random.randrange(83)]
    while len(s) < L:
        x = random.randrange(83)
        if x != s[-1]:
            s.append(x)
    return s
if __name__ == '__main__':
    # use messages with the shared prefix removed to avoid counting it 9 times
    # (keep E4 whole, and all others from index 25 on: rough dedup)
    seqs = {n: M[n] for n in NAMES}
    real = []
    for n in NAMES:
        real += ranks(seqs[n])
    n, mx, top, H, c = summary(real)
    print('eye  repeats', n, 'max rank', mx, 'top5 share %.3f' % top, 'entropy %.2f' % H)
    print('rank counts 0..15:', [c.get(i, 0) for i in range(16)])

    random.seed(1)
    tops, Hs, mxs, r1, r3 = [], [], [], [], []
    for trial in range(400):
        rr = []
        for nm in NAMES:
            rr += ranks(rand_nodouble(len(M[nm])))
        n2, mx2, top2, H2, c2 = summary(rr)
        tops.append(top2); Hs.append(H2); mxs.append(mx2); r1.append(c2.get(1,0)); r3.append(c2.get(3,0))
    def pct(xs, v):
        return sum(x <= v for x in xs) / len(xs)
    print('null top5 share mean %.3f  P(null<=eye) %.3f' % (sum(tops)/len(tops), pct(tops, top)))
    print('null entropy mean %.2f  P(null<=eye) %.3f' % (sum(Hs)/len(Hs), pct(Hs, H)))
    print('null max rank mean %.1f  P(null<=eye) %.3f' % (sum(mxs)/len(mxs), pct(mxs, mx)))
    print('rank1 eye %d null mean %.1f ; rank3 eye %d null mean %.1f' % (c.get(1,0), sum(r1)/len(r1), c.get(3,0), sum(r3)/len(r3)))
