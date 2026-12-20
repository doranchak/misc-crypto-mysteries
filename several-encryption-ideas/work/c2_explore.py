# Cipher 2: run-length view of the Wow!-style string (counts only)
import os
from collections import Counter
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
c = open(os.path.join(base, 'results/c2_ciphertext.txt')).read().strip()
val = {'.': 1}
for i, ch in enumerate('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'): val.setdefault(ch, i)
v = [val[ch] for ch in c]
print('symbols', len(v), 'sum', sum(v))
ev, od = Counter(v[0::2]), Counter(v[1::2])
print('even-index runs', sorted(ev.items()))
print('odd-index runs ', sorted(od.items()))
print('sum even', sum(v[0::2]), 'sum odd', sum(v[1::2]))
