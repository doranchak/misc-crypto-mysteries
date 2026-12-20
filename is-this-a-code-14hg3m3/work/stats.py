# Basic statistics of the transcription under several groupings
import sys, os, collections, math, itertools, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load
L = load()
def group(seq, rules):
    out = []; i = 0
    while i < len(seq):
        for a, b, c in rules:
            if seq[i] == a and i + 1 < len(seq) and seq[i + 1] == b:
                out.append(c); i += 2; break
        else:
            out.append(seq[i]); i += 1
    return out
def ic(seq):
    c = collections.Counter(seq); n = len(seq)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))
raw = [g for k in sorted(L) for g in L[k]]
R1 = [('ㄱ', 'ㄱ', 'ㄲ'), ('ㅂ', 'ㅂ', 'ㅃ'), ('ㅅ', 'ㅅ', 'ㅆ'), ('ㅓ', 'ㅣ', 'ㅔ'), ('ㅣ', 'ㅣ', 'ǁ')]
variants = {
    'atomic': raw,
    'kk only': group(raw, R1[:1]),
    'kk,bb,ss': group(raw, R1[:3]),
    'kk,bb,ss,eo+i': group(raw, R1[:4]),
    'all incl ii': group(raw, R1),
}
for name, s in variants.items():
    c = collections.Counter(s)
    print(f"{name:16s} n={len(s)} types={len(c)} IC={ic(s):.4f} kappa_r={1/len(c):.4f}")
# stationarity: per-symbol counts in first vs second half (atomic+kk etc)
s = variants['kk,bb,ss,eo+i']
h = len(s) // 2
A = collections.Counter(s[:h]); B = collections.Counter(s[h:])
chi = 0
print('symbol  firsthalf secondhalf')
for g in sorted(set(s), key=lambda g: -(A[g] + B[g])):
    e = (A[g] + B[g]) / 2
    chi += (A[g] - e) ** 2 / e + (B[g] - e) ** 2 / e
    print(f"{g}\t{A[g]}\t{B[g]}")
print('chi2', round(chi, 1), 'df', len(set(s)) - 1)
# permutation null for chi2 of halves
def chi_halves(t):
    h = len(t) // 2; A = collections.Counter(t[:h]); B = collections.Counter(t[h:]); x = 0
    for g in set(t):
        e = (A[g] + B[g]) / 2; x += (A[g] - e) ** 2 / e + (B[g] - e) ** 2 / e
    return x
random.seed(1); t = list(s); null = []
for _ in range(2000):
    random.shuffle(t); null.append(chi_halves(t))
print('null chi2 mean', round(sum(null) / len(null), 1), '99.9%', sorted(null)[1998])
