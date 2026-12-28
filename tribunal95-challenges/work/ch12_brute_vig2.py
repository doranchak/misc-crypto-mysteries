"""Challenge 12: exhaustive periodic-key search (key length 1-5) on the 12-letter first word of the
Morse layer, widened: six pre-maps (raw, QWERTY-decoded, QWERTY-encoded, Atbash, and two
compositions) x 3 operations x 4 post-maps (none, QWERTY-dec, QWERTY-enc, Atbash).
Quadgram prefilter per chunk, then dictionary word-cover score. Writes results/ch12_brute_vig2.txt."""
import itertools, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from common import Q
from ch12_lib import A, QW, atbash, qwerty_dec, seg_score

qe = lambda t: ''.join(QW[A.index(c)] for c in t)
raw = 'GYKWFOFERYWK'
pres = {'raw': raw, 'qd': qwerty_dec(raw), 'qe': qe(raw), 'ab': atbash(raw),
        'qd_ab': atbash(qwerty_dec(raw)), 'ab_qd': qwerty_dec(atbash(raw))}
qd_map = np.array([QW.index(c) for c in A])            # letter -> its QWERTY index (decode)
qe_map = np.array([A.index(c) for c in QW])            # index i -> QWERTY letter (encode)
ab_map = np.array([25 - i for i in range(26)])
posts = {'': None, 'qd': qd_map, 'qe': qe_map, 'ab': ab_map}
keep = []
for pn, t in pres.items():
    x = np.array([A.index(c) for c in t], dtype=np.int16)
    n = len(x)
    for L in range(1, 6):
        keys = np.array(list(itertools.product(range(26), repeat=L)), dtype=np.int16)
        for chunk in np.array_split(keys, max(1, len(keys) // 400000)):
            kk = chunk[:, [i % L for i in range(n)]]
            for op in ('dec', 'enc', 'beau'):
                if op == 'dec': p = (x[None, :] - kk) % 26
                elif op == 'enc': p = (x[None, :] + kk) % 26
                else: p = (kk - x[None, :]) % 26
                for qn, m in posts.items():
                    pp = p if m is None else m[p]
                    sc = Q[pp[:, :-3], pp[:, 1:-2], pp[:, 2:-1], pp[:, 3:]].mean(axis=1)
                    top = np.argpartition(-sc, 200)[:200] if len(sc) > 200 else np.arange(len(sc))
                    for i in top:
                        keep.append((float(sc[i]), pn, L, op, qn, ''.join(A[v] for v in chunk[i]),
                                     ''.join(A[v] for v in pp[i])))
keep.sort(reverse=True)
keep = keep[:20000]
scored = sorted(((seg_score(s), q, pn, L, op, qn, k, s) for q, pn, L, op, qn, k, s in keep), reverse=True)
with open(os.path.join(ROOT, 'results', 'ch12_brute_vig2.txt'), 'w') as f:
    seen = set()
    for r in scored:
        if r[7] in seen: continue
        seen.add(r[7])
        f.write(f'{r[0]:6.2f} q={r[1]:6.2f} pre={r[2]:5s} L={r[3]} {r[4]:4s} post={r[5]:2s} key={r[6]:6s} {r[7]}\n')
        if len(seen) >= 300: break
print(open(os.path.join(ROOT, 'results', 'ch12_brute_vig2.txt')).read()[:2500])
