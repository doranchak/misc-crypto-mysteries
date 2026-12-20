import sys; sys.path.insert(0, '.')
from grid import ROWS, FLAT, LETTERS
from collections import Counter
print(len(FLAT), len(LETTERS))
print(LETTERS)
print(sorted(Counter(LETTERS).items(), key=lambda x:-x[1]))
print(Counter(c for c in FLAT if c.isdigit()))
# columns
cols = ["".join(r[c] for r in ROWS) for c in range(14)]
print("cols:", " ".join(cols))
print("cols up:", " ".join(c[::-1] for c in cols))
# boustrophedon
print("boustro:", "".join(r if i%2==0 else r[::-1] for i,r in enumerate(ROWS)))
# every kth letter
for k in range(2,8):
    for s in range(k):
        print(k, s, LETTERS[s::k])
