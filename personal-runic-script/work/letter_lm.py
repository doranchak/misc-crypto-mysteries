"""Letter 4-gram LM (same format as phon_lm.py) from the lyric lines, letters a-z only, no spaces.
usage: letter_lm.py LYRICS_LINES OUTDIR"""
import sys, os, numpy as np
txt = open(sys.argv[1]).read()
A = 26
seqs = []
for line in txt.split('\n'):
    v = np.frombuffer(''.join(ch for ch in line if 'a' <= ch <= 'z').encode(), dtype=np.uint8).astype(np.int64) - 97
    if len(v): seqs.append(v)
v = np.concatenate(seqs)
c = [None] + [np.zeros(A ** n) for n in range(1, 5)]
for n in range(1, 5):
    idx = np.zeros(len(v) - n + 1, dtype=np.int64)
    for k in range(n): idx = idx * A + v[k:len(v) - n + 1 + k]
    c[n] += np.bincount(idx, minlength=A ** n)
N = c[1].sum(); p1 = (c[1] + 0.5) / (N + 13)
def cond(n):
    ctx = c[n].reshape(-1, A).sum(1)
    with np.errstate(invalid='ignore', divide='ignore'):
        r = c[n].reshape(-1, A) / ctx[:, None]
    return np.nan_to_num(r).reshape(-1)
P2 = 0.75 * cond(2) + 0.25 * np.tile(p1, A)
P3 = 0.6 * cond(3) + 0.28 * np.tile(cond(2), A) + 0.12 * np.tile(p1, A * A)
P4 = 0.45 * cond(4) + 0.3 * np.tile(cond(3), A) + 0.17 * np.tile(cond(2), A * A) + 0.08 * np.tile(p1, A ** 3)
for name, arr in (('lp1', p1), ('lp2', P2), ('lp3', P3), ('lp4', P4)):
    np.log10(np.maximum(arr, 1e-9)).astype(np.float32).tofile(f'{sys.argv[2]}/letters.{name}')
open(f'{sys.argv[2]}/letters.alph', 'w').write('\n'.join(chr(97 + i) for i in range(26)) + '\n')
print('letters', int(N))
