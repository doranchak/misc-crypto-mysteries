"""Autokey tests (plaintext- and ciphertext-autokey, Vigenere/Beaufort/variant) for a ciphertext file; primer by hill-climb."""
import sys, os, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
ct = clean(open(sys.argv[1]).read()); c = [ord(x)-65 for x in ct]
def dec(primer, mode, kind):
    k = len(primer); p = []
    for i, x in enumerate(c):
        if i < k: key = primer[i]
        else: key = p[i-k] if kind == 'pt' else c[i-k]
        y = (x-key) % 26 if mode == 'vig' else ((key-x) % 26 if mode == 'beau' else (x+key) % 26)
        p.append(y)
    return ''.join(A[v] for v in p)
best = []
rnd = random.Random(0)
for kind in ('pt', 'ct'):
    for mode in ('vig', 'beau', 'var'):
        for k in range(1, 13):
            bk = None
            for rs in range(4):
                pr = [rnd.randrange(26) for _ in range(k)]; s = qscore(dec(pr, mode, kind)); improved = True
                while improved:
                    improved = False
                    for i in range(k):
                        for v in range(26):
                            old = pr[i]; pr[i] = v; s2 = qscore(dec(pr, mode, kind))
                            if s2 > s: s = s2; improved = True
                            else: pr[i] = old
                if bk is None or s > bk[0]: bk = (s, pr[:])
            best.append((bk[0], kind, mode, k, ''.join(A[v] for v in bk[1])))
best.sort(reverse=True)
for b in best[:4]: print(round(b[0], 3), b[1:], dec([ord(x)-65 for x in b[4]], b[2], b[1])[:80] if b[0] > -4.8 else '')
