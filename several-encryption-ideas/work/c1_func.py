# Cipher 1: is C_i a function of some small context? (counts only)
import re, os
from collections import defaultdict
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = re.sub(r'[^A-Z]', '', open(os.path.join(base, 'results/c1_ciphertext.txt')).read())
P = re.sub(r'[^A-Z]', '', open(os.path.join(base, 'private/plaintext_yefim.txt')).read().upper())
n = len(C)
def test(name, ctx):
    m = defaultdict(set); cnt = defaultdict(int)
    for i in range(n):
        key = ctx(i)
        if key is None: continue
        m[key].add(C[i]); cnt[key] += 1
    rep = [k for k in m if cnt[k] >= 2]
    consistent = sum(1 for k in rep if len(m[k]) == 1)
    print(f'{name:40s} contexts seen>=2: {len(rep):4d}  consistent: {consistent:4d}')
test('P_i', lambda i: P[i])
test('P_i,P_i-1', lambda i: (P[i], P[i-1]) if i else None)
test('P_i,C_i-1', lambda i: (P[i], C[i-1]) if i else None)
test('P_i,P_i+1', lambda i: (P[i], P[i+1]) if i < n-1 else None)
test('P_i,P_i-1,P_i-2', lambda i: (P[i], P[i-1], P[i-2]) if i > 1 else None)
test('P_i,C_i-1,P_i-1', lambda i: (P[i], C[i-1], P[i-1]) if i else None)
test('P_i,C_i-1,C_i-2', lambda i: (P[i], C[i-1], C[i-2]) if i > 1 else None)
test('P_i, i%20', lambda i: (P[i], i % 20))
test('P_i, i%26', lambda i: (P[i], i % 26))
