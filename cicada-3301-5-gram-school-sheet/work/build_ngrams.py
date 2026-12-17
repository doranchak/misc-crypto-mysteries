"""Build letter-quadgram log-prob tables (26^4, float32) from Gutenberg texts.
Usage: python3.11 -I build_ngrams.py OUT.npy TEXT.txt [...]
Accents are stripped (á->A, ñ->N) so Spanish text maps onto A-Z."""
import sys, re, unicodedata
import numpy as np
c = np.zeros((26,) * 4, dtype=np.float64)
for path in sys.argv[2:]:
    t = open(path, encoding="utf-8", errors="replace").read()
    a0 = t.find("*** START"); b0 = t.find("*** END")
    if a0 > 0 and b0 > a0: t = t[a0:b0]
    t = unicodedata.normalize("NFKD", t)
    s = re.sub("[^A-Z]", "", t.upper())
    a = np.frombuffer(s.encode("ascii", "ignore"), dtype=np.uint8).astype(np.int64) - 65
    a = a[(a >= 0) & (a < 26)]
    np.add.at(c, (a[:-3], a[1:-2], a[2:-1], a[3:]), 1)
lp = np.log((c + 0.5) / (c.sum() + 0.5 * 26 ** 4)).astype(np.float32)
np.save(sys.argv[1], lp)
print("quadgrams", int(c.sum()))
