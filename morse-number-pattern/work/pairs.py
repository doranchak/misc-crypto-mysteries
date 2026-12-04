import sys
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/morse-number-pattern/work')
from data import NUMBERS
t = NUMBERS.split()
PT = "UPDATE BY XMAS NEW MAP MYOGI NEW CARS S15 SILVIA EK9 TYPE R GT86 SUPRA MK4 MORE CONTENT IF TIME PERMITS"
G = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ123456789 '
assert len(PT) == len(t)
for j in range(3):
    print('col', j)
    seen = {}
    for i in range(j, len(t), 3):
        ch = PT[i]; n = G.index(ch); r, c = n // 6 + 1, n % 6 + 1
        seen.setdefault((r, c, ch), set()).add(t[i])
    for (r, c, ch), xs in sorted(seen.items()):
        print('  %s (%d,%d) -> %s' % (repr(ch), r, c, sorted(xs)))
