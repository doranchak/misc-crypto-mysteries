# word-pattern backtracking solver on the column-aligned stream
import sys
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/morse-number-pattern/work')
from data import NUMBERS
from collections import defaultdict
t = NUMBERS.split()
D = [0, 10, 84]
SPACE = {0: '24', 1: '14', 2: '440'}
words, cur = [], []
for i, x in enumerate(t):
    if x == SPACE[i % 3]:
        words.append(cur); cur = []
    elif len(x) == 3:
        cur.append('#' + x)
    else:
        cur.append((int(x) + D[i % 3]) % 100)
words.append(cur)
print(words)
freq = {}
for line in open('/Users/doranchak/projects/github/misc-crypto-mysteries/malbolge-cipher/work/words60k.txt'):
    w, c = line.split()
    if w.isalpha():
        freq[w.lower()] = int(c)
def pat(seq):
    m = {}; return tuple(m.setdefault(s, len(m)) for s in seq)
bypat = defaultdict(list)
for w in freq:
    bypat[(len(w), pat(w))].append(w)
