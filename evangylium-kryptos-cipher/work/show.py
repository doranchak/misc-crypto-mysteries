import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ct import CT, KA
AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
key, ph, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
letters = [i for i, c in enumerate(CT) if c.isalpha()]
out = []
for n in range(a, b):
    i = letters[n]
    out.append(AZ[(KA.index(CT[i]) - AZ.index(key[(n + ph) % len(key)])) % 26])
print(a, b, "".join(out))
