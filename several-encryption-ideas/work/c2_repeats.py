# Cipher 2: long repeated substrings in the folded string (with positions)
import os
from collections import defaultdict
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
c = open(os.path.join(base, 'results/c2_ciphertext.txt')).read().strip()
for L in (30, 24, 20, 16):
    d = defaultdict(list)
    for i in range(len(c) - L + 1): d[c[i:i+L]].append(i)
    reps = {k: v for k, v in d.items() if len(v) > 1}
    print(L, 'repeated substrings:', len(reps))
    for k, v in list(reps.items())[:12]: print('   ', k, v)
