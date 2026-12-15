"""Build German quadgram log10-probabilities (letters only) from de_corpus.txt -> results/de_quad.bin (float32, 26^4)."""
import os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(HERE, 'de_corpus.txt')).read().upper()
t = ''.join(ch for ch in t if 'A' <= ch <= 'Z')
a = np.frombuffer(t.encode(), dtype=np.uint8).astype(np.int64) - 65
idx = ((a[:-3] * 26 + a[1:-2]) * 26 + a[2:-1]) * 26 + a[3:]
cnt = np.bincount(idx, minlength=26 ** 4).astype(np.float64)
tot = cnt.sum()
lp = np.log10((cnt + 0.01) / tot).astype(np.float32)   # floor ~ log10(0.01/N)
lp.tofile(os.path.join(HERE, '..', 'results', 'de_quad.bin'))
print('letters', len(t), 'distinct quadgrams', int((cnt > 0).sum()), 'floor', float(lp.min()))
