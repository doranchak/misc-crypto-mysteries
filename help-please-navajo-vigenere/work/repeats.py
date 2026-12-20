import re
import os
CT = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', 'ciphertext.txt')).read()
L = ''.join(c for c in CT if c.isalpha())
print(L)
from collections import defaultdict
for n in range(2, 8):
    d = defaultdict(list)
    for i in range(len(L)-n+1):
        d[L[i:i+n]].append(i)
    for k, v in d.items():
        if len(v) > 1:
            print(n, k, v, [v[j+1]-v[j] for j in range(len(v)-1)])
