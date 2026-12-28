"""Letters-only 4-gram tables (lm/<lang>.nq4, float32 26^4 log-probs) for keycrypt.c / kwsearch.py.
usage: make_nq4.py lang corpus.txt"""
import sys, re, unicodedata, numpy as np
lang, f = sys.argv[1], sys.argv[2]
s = unicodedata.normalize('NFKD', open(f, encoding='utf-8', errors='ignore').read().lower())
s = re.sub(r'[^a-z]', '', ''.join(c for c in s if not unicodedata.combining(c)))
a = np.frombuffer(s.encode(), dtype=np.uint8).astype(np.int64) - 97
c4 = np.bincount(((a[:-3] * 26 + a[1:-2]) * 26 + a[2:-1]) * 26 + a[3:], minlength=26 ** 4).astype(float)
np.log((c4 + 0.01) / c4.sum()).astype(np.float32).tofile(f'lm/{lang}.nq4')
