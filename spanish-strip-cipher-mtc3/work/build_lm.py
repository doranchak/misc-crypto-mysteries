"""Build (1) an AZdecrypt-style 5-gram byte table (26^5 bytes, value = 20 + 133*ln(c)/ln(cmax), 0 = unseen)
from a letters text, and (2) a word log10-unigram dictionary, from Leipzig Wortschatz sentence files.
Usage: python3.11 -I build_lm.py OUTPREFIX SENTENCES.txt [SENTENCES2.txt ...]
Writes OUTPREFIX.5g.bin and OUTPREFIX.words (word count)."""
import math, re, sys, unicodedata
from collections import Counter
import numpy as np

def norm(t):
    t = unicodedata.normalize("NFD", t.upper().replace("Ñ", "N"))
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"[^A-Z]+", " ", t).strip()

out = sys.argv[1]
counts = np.zeros(26 ** 5, dtype=np.int64)
wc = Counter()
P = np.array([26 ** 4, 26 ** 3, 26 ** 2, 26, 1], dtype=np.int64)
for fn in sys.argv[2:]:
    for line in open(fn, encoding="utf-8", errors="replace"):
        parts = line.rstrip("\n").split("\t")
        s = norm(parts[-1])
        if not s: continue
        wc.update(s.split())
        a = np.frombuffer(s.replace(" ", "").encode(), dtype=np.uint8).astype(np.int64) - 65
        if len(a) < 5: continue
        idx = a[:-4] * P[0] + a[1:-3] * P[1] + a[2:-2] * P[2] + a[3:-1] * P[3] + a[4:] * P[4]
        np.add.at(counts, idx, 1)
cmax = counts.max()
v = np.zeros(26 ** 5, dtype=np.uint8)
nz = counts > 0
v[nz] = np.clip(np.round(20 + 133 * np.log(counts[nz]) / np.log(cmax)), 1, 255).astype(np.uint8)
v.tofile(out + ".5g.bin")
with open(out + ".words", "w") as f:
    for w, c in wc.most_common():
        f.write("%d %s\n" % (c, w))
print("5-grams nonzero", int(nz.sum()), "cmax", int(cmax), "words", len(wc))
