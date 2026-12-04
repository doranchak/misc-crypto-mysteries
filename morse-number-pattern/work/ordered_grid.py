import sys
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/morse-number-pattern/work')
from lm import *
from data import NUMBERS
t = NUMBERS.split()
lm = LM(corpus())
ALPHS = {'A-Z0-9': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', '0-9A-Z': '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'}
def rc_col0(v):  # col-0 frame value (0..99) -> (row, col) with cs window 9..14
    u = v % 10; cs = u if u >= 9 else u + 10
    rs = ((v - cs) // 10) % 10
    return rs, cs - 9   # col 0..5
res = []
for d1 in [10]:
  for d2 in range(100):
    D = [0, d1, d2]
    vals = []
    for i, x in enumerate(t):
        v = int(x) % 100
        vals.append(rc_col0((v + D[i % 3]) % 100))
    for an, al in ALPHS.items():
      for order in ['row', 'col']:
        for r0 in range(10):
            out = []
            for (rs, c) in vals:
                r = (rs - r0) % 10
                n = r * 6 + c if order == 'row' else c * 6 + r if r < 6 else 99
                ch = al[n] if 0 <= n < len(al) else ' '
                out.append(ch)
            s = ''.join(out)
            ids = [0 if not ch.isalpha() else ord(ch) - 64 for ch in s]
            res.append((lm.score_ids(ids) / len(ids), d2, an, order, r0, s))
res.sort(reverse=True)
for r in res[:10]: print(round(r[0], 3), r[1:5], r[5])
