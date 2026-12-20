# Cipher 1: letter-by-letter shifts k = C - P (mod 26) against u/YefimShifrin's plaintext (prints numbers only)
import re, os
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = re.sub(r'[^A-Z]', '', open(os.path.join(base, 'results/c1_ciphertext.txt')).read())
P = re.sub(r'[^A-Z]', '', open(os.path.join(base, 'private/plaintext_yefim.txt')).read().upper())
print(len(C), len(P))
n = min(len(C), len(P))
k = [(ord(C[i]) - ord(P[i])) % 26 for i in range(n)]
print('shifts:', k[:80])
pi = [ord(x) - 65 for x in P]; ci = [ord(x) - 65 for x in C]
# relation to previous plaintext / cipher letter
for lag in (1, 2):
    for nm, src in (('P', pi), ('C', ci)):
        d = [(k[i] - src[i-lag]) % 26 for i in range(lag, n)]
        from collections import Counter
        print(f'k - {nm}[i-{lag}] most common:', Counter(d).most_common(4))
d = [(k[i] - k[i-1]) % 26 for i in range(1, n)]
from collections import Counter
print('k diffs most common', Counter(d).most_common(5))

print('--- shifts grouped by plaintext letter, in order of occurrence ---')
by = {}
for i in range(n):
    by.setdefault(P[i], []).append(k[i])
for L in 'ETAOH':
    print(L, by[L][:30])
print('--- cipher letters grouped by plaintext letter ---')
byc = {}
for i in range(n):
    byc.setdefault(P[i], []).append(ci[i])
for L in 'ETAOH':
    print(L, byc[L][:30])
