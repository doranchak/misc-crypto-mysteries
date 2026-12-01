# Brute-force keyword-mixed monoalphabetic alphabets (K1/K2 style, all shifts) for a short ciphertext
import sys, numpy as np
sys.path.insert(0, '.')
from solved import *
from ngram import T
c = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].isalpha() else CHUNKS[1]
words = set()
for f in ['/Users/doranchak/projects/github/standup5x5/words_alpha.txt', '/usr/share/dict/words']:
    for w in open(f):
        w = w.strip().upper()
        if w.isalpha() and 3 <= len(w) <= 20: words.add(w)
words = sorted(words)
def keyed(k):
    s = []
    for ch in k + A:
        if ch not in s: s.append(ch)
    return s
ci = np.array([ord(x) - 65 for x in c])
K = np.array([[ord(x) - 65 for x in keyed(w)] for w in words], dtype=np.int64)  # (N,26)
N = len(words)
results = []
def score_batch(Pidx):  # Pidx (M, len) plaintext indices
    k = ((((Pidx[:, :-4] * 26 + Pidx[:, 1:-3]) * 26 + Pidx[:, 2:-2]) * 26 + Pidx[:, 3:-1]) * 26 + Pidx[:, 4:])
    return T[k].sum(1) / k.shape[1]
inv = np.argsort(K, axis=1)  # inv[n, letter] = position of letter in keyed alphabet
for s in range(26):
    # K2: cipher alphabet = keyed shifted by s: plaintext letter i -> K[(i+s)%26]; decrypt: p = (pos(c) - s) % 26
    P = (inv[:, ci] - s) % 26
    sc = score_batch(P)
    for n in np.argsort(-sc)[:5]: results.append((sc[n], 'K2', words[n], s))
    # K1: plain alphabet keyed: cipher letter = A[(pos_K(p)+s)%26]; decrypt p = K[(c - s)%26]
    P = K[:, (ci - s) % 26]
    sc = score_batch(P)
    for n in np.argsort(-sc)[:5]: results.append((sc[n], 'K1', words[n], s))
    # reversed keyed alphabets
    Kr = K[:, ::-1]; invr = np.argsort(Kr, axis=1)
    P = (invr[:, ci] - s) % 26; sc = score_batch(P)
    for n in np.argsort(-sc)[:5]: results.append((sc[n], 'K2r', words[n], s))
    P = Kr[:, (ci - s) % 26]; sc = score_batch(P)
    for n in np.argsort(-sc)[:5]: results.append((sc[n], 'K1r', words[n], s))
results.sort(reverse=True)
def dec(kind, w, s):
    Kk = keyed(w)
    if kind.endswith('r'): Kk = Kk[::-1]
    if kind.startswith('K2'): return ''.join(A[(Kk.index(ch) - s) % 26] for ch in c)
    return ''.join(Kk[(A.index(ch) - s) % 26] for ch in c)
for r in results[:25]: print(round(float(r[0]), 1), r[1], r[2], r[3], dec(r[1], r[2], r[3]))
