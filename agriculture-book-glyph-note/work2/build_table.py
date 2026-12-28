"""Build an AZdecrypt-format 5-gram byte table (26^5 bytes) from raw text, diacritics stripped,
values quantile-matched to a reference table (jarlve English 5-grams) so solver settings carry over.
usage: build_table.py TEXT REF.bin OUT.bin [LETTERS_OUT]"""
import sys, unicodedata, re
import numpy as np
txt, ref, out = sys.argv[1:4]
s = open(txt, encoding='utf-8', errors='ignore').read().lower().replace('ł', 'l')
s = unicodedata.normalize('NFKD', s)
s = ''.join(ch for ch in s if not unicodedata.combining(ch))
letters = re.sub('[^a-z]', '', s)
if len(sys.argv) > 4:
    # keep a word-spaced version for control plaintexts
    open(sys.argv[4], 'w').write(re.sub('[^a-z\n ]', '', s))
L = np.frombuffer(letters.encode(), dtype=np.uint8).astype(np.int64) - 97
n = 5; N = len(L)
idx = np.zeros(N - n + 1, dtype=np.int64)
for k in range(n): idx = idx * 26 + L[k:N - n + 1 + k]
c = np.bincount(idx, minlength=26 ** n)
bh = np.fromfile(ref, dtype=np.uint8); nz = c > 0
lc = np.log(c[nz].astype(np.float64)); order = np.argsort(lc, kind='stable')
ranks = np.empty_like(order); ranks[order] = np.arange(len(order)); q = ranks / max(1, len(order) - 1)
bhv = np.sort(bh[bh > 0]); v = np.zeros(26 ** n, dtype=np.uint8)
v[nz] = bhv[np.minimum((q * (len(bhv) - 1)).astype(np.int64), len(bhv) - 1)]
v.tofile(out)
freq = np.bincount(L, minlength=26) / N
print(out, 'letters', N, 'nonzero 5-grams', int(nz.sum()), 'top letters', ''.join(chr(97 + i) for i in np.argsort(-freq)[:10]))
