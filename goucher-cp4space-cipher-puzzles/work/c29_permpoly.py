"""Cipher 29: 257-char transposition; test position maps given by permutation polynomials over GF(257)
(monomials a*x^k+b with gcd(k,256)=1), in both directions; score with quadgrams on letters."""
import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import Q, qscore
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
d = {p['id']: p for p in json.load(open(B+'/src/cp4space/posts_cat5.json'))}
import re, html
raw = d[1765]['content']['rendered']; ct = html.unescape(re.search(r'<pre>(.*?)</pre>', raw, re.S).group(1)).replace('\xa0', ' ').replace('\n', '')
assert len(ct) == 257, len(ct)
open(B+'/src/ct/29.txt', 'w').write(ct+'\n')
P = 257; C = np.array([ord(c) for c in ct])
best = []
xs = np.arange(P)
for k in range(1, 256, 2):
    xk = np.array([pow(int(x), k, P) for x in xs])
    for a in range(1, P):
        base = (a*xk) % P
        for b in range(P):
            perm = (base + b) % P
            # direction 1: plaintext[i] = ct[perm[i]]
            for dirn in (0, 1):
                if dirn == 0: pt = C[perm]
                else:
                    pt = np.empty(P, dtype=C.dtype); pt[perm] = C
                # quick score: count of 'e','t',' ' bigrams 'th','he'
                s = pt.tobytes()
                best.append(0) if False else None
                txt = bytes(pt.astype(np.uint8))
                sc = txt.count(b'the') + txt.count(b' th') + txt.count(b'he ')
                if sc >= 6: best.append((sc, k, a, b, dirn, txt.decode('latin1')))
best.sort(reverse=True)
for x in best[:8]: print(x[:5], x[5][:100])
