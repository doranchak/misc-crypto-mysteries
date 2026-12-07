"""Letter 4-gram language model (interpolated Witten-Bell), letters only, no spaces.
Trained once on the classic-novel Gutenberg sample + 3M subtitle lines; cached as results/charlm4.npy."""
import os, sys, glob, gzip, re
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, 'cache'); os.makedirs(CACHE, exist_ok=True)
F = os.path.join(CACHE, 'charlm4.npy')
CORP = os.environ.get('Z18CORP', '/private/tmp/claude-501/-Users-doranchak-projects-github-misc-crypto-mysteries/a9f2f8c8-5b8c-4f16-86b9-93b568bdf349/scratchpad/corp')
def _letters(s):
    b = np.frombuffer(re.sub(rb'[^A-Z]', b'', s.upper()), dtype=np.uint8)
    return (b - 65).astype(np.int64)
def train():
    parts = []
    for f in sorted(glob.glob(os.path.join(CORP, 'gut', '*.txt'))):
        parts.append(_letters(open(f, 'rb').read()))
    with gzip.open(os.path.join(CORP, 'subs', 'en.txt.gz'), 'rb') as g:
        buf = []
        for i, line in enumerate(g):
            if i >= 3_000_000: break
            buf.append(line)
        parts.append(_letters(b''.join(buf)))
    x = np.concatenate(parts)
    P = None
    counts = []
    for n in range(1, 5):
        idx = np.zeros(len(x) - n + 1, dtype=np.int64)
        for k in range(n): idx = idx * 26 + x[k:len(x) - n + 1 + k]
        counts.append(np.bincount(idx, minlength=26 ** n).astype(np.float64).reshape((26,) * n))
    # Witten-Bell interpolation
    p1 = (counts[0] + 1) / (counts[0].sum() + 26)
    P = p1
    for n in range(2, 5):
        c = counts[n - 1]
        tot = c.sum(axis=-1, keepdims=True); typ = (c > 0).sum(axis=-1, keepdims=True)
        lower = np.broadcast_to(P[(None,) * 0], c.shape) if n == 2 else np.broadcast_to(P[None, ...], c.shape)
        with np.errstate(invalid='ignore', divide='ignore'):
            pn = (c + typ * lower) / (tot + typ)
        pn = np.where(tot + typ > 0, pn, lower)
        P = pn
    np.save(F, P.astype(np.float32))
    return P, len(x)
def load():
    if not os.path.exists(F):
        P, n = train(); print('trained char LM on', n, 'letters', file=sys.stderr)
    return np.load(F).astype(np.float64)
if __name__ == '__main__':
    P = load()
    print(P.shape, P.sum(axis=-1).min(), P.sum(axis=-1).max())
    def lp(s):
        s = [ord(c) - 65 for c in s]; t = 0
        for i in range(3, len(s)): t += np.log10(P[s[i-3], s[i-2], s[i-1], s[i]])
        return t / (len(s) - 3)
    for s in ('ILIKEKILLINGPEOPLEBECAUSE', 'EBEORIETEMETHHPITI', 'QXZJQXZJQXZJQXZJ'):
        print(s, round(lp(s), 3))
