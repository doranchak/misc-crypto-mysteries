import sys
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/morse-number-pattern/work')
from data import NUMBERS
from collections import Counter
t = NUMBERS.split()
# per-column (row,col) decomposition from the units-digit window
LOW = {0: 9, 1: 9, 2: 5}   # smallest column-sum digit in each ciphertext column
def rc(x, j):
    v = int(x)
    u = v % 10
    cs = u if u >= LOW[j] else u + 10
    rs = (v - cs) // 10
    return rs, cs
for j in range(3):
    s = sorted({rc(x, j) for i, x in enumerate(t) if i % 3 == j})
    print('col', j, s)
