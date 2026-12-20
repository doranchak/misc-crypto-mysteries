# Cipher 2: joint distribution of (even, odd) symbol pairs
import os
from collections import Counter
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
c = open(os.path.join(base, 'results/c2_ciphertext.txt')).read().strip()
VAL = {'.': 1}
for i, ch in enumerate('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'): VAL.setdefault(ch, i)
v = [VAL[ch] for ch in c]
pairs = Counter(zip(v[0::2], v[1::2]))
As = sorted(set(v[0::2])); Bs = sorted(set(v[1::2]))
print('A\\B ' + ''.join(f'{b:5d}' for b in Bs))
for a in As:
    print(f'{a:3d} ' + ''.join(f'{pairs.get((a, b), 0):5d}' for b in Bs))
print('distinct pairs', len(pairs))
# also (odd, next even)
pairs2 = Counter(zip(v[1::2], v[2::2]))
print('distinct (B,nextA) pairs', len(pairs2))
# conditional: distribution of B after given A, of A after B
