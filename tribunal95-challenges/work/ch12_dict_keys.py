"""Challenge 12: dictionary attack on the two leftover strings of the Morse layer.
Every word of the 50k list (and its reverse) as a Vigenere/Beaufort/variant key, on the raw
and QWERTY-decoded forms, forward and reversed text. Keep outputs that split fully into
common words (score per letter)."""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
QW = 'QWERTYUIOPASDFGHJKLZXCVBNM'
words = []
W = {}
for i, line in enumerate(open(os.path.join(HERE, 'data', 'count_1w_top50k.txt'))):
    w, c = line.split(); w = w.upper()
    if not w.isalpha():
        continue
    words.append(w)
    if i < 20000 and (len(w) >= 3 or w in ('A', 'I', 'AN', 'AT', 'BE', 'BY', 'DO', 'GO', 'HE', 'IF', 'IN', 'IS', 'IT', 'ME', 'MY', 'NO', 'OF', 'ON', 'OR', 'SO', 'TO', 'UP', 'US', 'WE')):
        W[w] = math.log10(int(c))

def seg_score(s):
    n = len(s); best = [0.0] + [-1e9] * n
    for i in range(1, n + 1):
        best[i] = best[i - 1] - 4
        for j in range(max(0, i - 14), i):
            w = s[j:i]
            if w in W:
                best[i] = max(best[i], best[j] + W[w] - 9.5)
    return best[n] / n

qd = lambda t: ''.join(A[QW.index(c)] for c in t)
texts = {'w1raw': 'GYKWFOFERYWK', 'w1qw': qd('GYKWFOFERYWK'), 'clraw': 'VCWVXBYNZM', 'clqw': qd('VCWVXBYNZM')}
extra = ['BINGO', 'BLOODRINGWINDLAUGHTERTEAPOT', 'ENIGMA', 'SHESHACH', 'NAGASAKI', 'FATMAN', 'FATMANCITY',
         'SPAMMIMIC', 'WAKANDA', 'GRAHAM', 'EMPTY', 'VIGNERE', 'SECRET', 'REVERSE', 'TRIBUNAL', 'QWERTY',
         'DIGRAPH', 'PHI', 'TICKTOCK']
keys = set(words[:50000]) | set(extra)
keys |= {k[::-1] for k in keys}
keys = sorted(k for k in keys if 3 <= len(k) <= 30)
res = []
for tn, t in texts.items():
    for rv in (0, 1):
        tt = t[::-1] if rv else t
        x = np.array([A.index(c) for c in tt])
        n = len(x)
        for k in keys:
            kk = np.array([A.index(c) for c in (k * (n // len(k) + 1))[:n]])
            for op, z in (('dec', (x - kk) % 26), ('enc', (x + kk) % 26), ('beau', (kk - x) % 26)):
                s = ''.join(A[v] for v in z)
                for post, ss in (('', s), ('ab', s.translate(str.maketrans(A, A[::-1])))):
                    sc = seg_score(ss)
                    if sc > -0.2:
                        res.append((sc, tn, rv, k, op, post, ss))
res.sort(reverse=True)
seen = set()
for r in res:
    if r[6] in seen: continue
    seen.add(r[6])
    print(f'{r[0]:6.2f} {r[1]:6s} {"rev" if r[2] else "   "} key={r[3]:14.14s} {r[4]:5s} {r[5]:2s} {r[6]}')
    if len(seen) >= 40: break
