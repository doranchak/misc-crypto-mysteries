# Build an interpolated (Jelinek-Mercer) letter 4-gram log-prob table (no spaces) from corpus/*.txt
# Output: lm4.bin = float32[26^4], index ((a*26+b)*26+c)*26+d, value log p(d|abc)
import glob, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
txt = ''.join(open(f, encoding='utf-8', errors='ignore').read().lower() for f in sorted(glob.glob(os.path.join(HERE, 'corpus', '*.txt'))))
s = np.frombuffer(''.join(c for c in txt if 'a' <= c <= 'z').encode(), dtype=np.uint8).astype(np.int64) - 97
print('letters', len(s))
c1 = np.bincount(s, minlength=26).astype(float)
c2 = np.bincount(s[:-1] * 26 + s[1:], minlength=26**2).astype(float).reshape(26, 26)
c3 = np.bincount((s[:-2] * 26 + s[1:-1]) * 26 + s[2:], minlength=26**3).astype(float).reshape(26, 26, 26)
c4 = np.bincount(((s[:-3] * 26 + s[1:-2]) * 26 + s[2:-1]) * 26 + s[3:], minlength=26**4).astype(float).reshape(26, 26, 26, 26)
p1 = (c1 + 1) / (c1.sum() + 26)
def cond(c):
    tot = c.sum(-1, keepdims=True)
    return np.where(tot > 0, c / np.maximum(tot, 1), 0.0)
p2 = cond(c2); p3 = cond(c3); p4 = cond(c4)
P = 0.4 * p4 + 0.3 * p3[None, :, :, :] + 0.2 * p2[None, None, :, :] + 0.1 * p1[None, None, None, :]
lp = np.log(P).astype(np.float32)
lp.tofile(os.path.join(HERE, 'lm4.bin'))
# unigram for reference
np.savetxt(os.path.join(HERE, 'unigram.txt'), p1)
# per-char score of held-in English sample vs random
samp = s[:20000]
idx = ((samp[:-3] * 26 + samp[1:-2]) * 26 + samp[2:-1]) * 26 + samp[3:]
print('english mean logp/char', lp.ravel()[idx].mean())
rnd = np.random.default_rng(0).permutation(samp)
idx = ((rnd[:-3] * 26 + rnd[1:-2]) * 26 + rnd[2:-1]) * 26 + rnd[3:]
print('shuffled mean logp/char', lp.ravel()[idx].mean())
