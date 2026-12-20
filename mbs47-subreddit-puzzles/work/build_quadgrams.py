"""Build a small English letter-quadgram log-probability table (26^4, float32)
from plain-text files given on the command line (letters only, add-0.5 smoothing).
Usage: build_quadgrams.py OUT.npy TEXT.txt [...]"""
import sys, re
import numpy as np

c = np.zeros((26,) * 4, dtype=np.float64)
for path in sys.argv[2:]:
    s = re.sub("[^A-Z]", "", open(path, encoding="utf-8", errors="replace").read().upper())
    a = np.frombuffer(s.encode(), dtype=np.uint8) - 65
    np.add.at(c, (a[:-3], a[1:-2], a[2:-1], a[3:]), 1)
lp = np.log((c + 0.5) / (c.sum() + 0.5 * 26 ** 4)).astype(np.float32)
np.save(sys.argv[1], lp)
print("quadgrams", int(c.sum()))
