# Build a spaceless char 5-gram LM (Jelinek-Mercer interpolated 1..5-grams) as a dense
# table L5[a,b,c,d,e] = log P(e | a b c d), plus lower-order tables for the first letters.
# usage: python3.11 -I build_lm.py <letters.txt> <out.npz>
import sys, numpy as np
txt = open(sys.argv[1]).read()
a = (np.frombuffer(txt.encode(), dtype=np.uint8) - 97).astype(np.int64)
N = len(a)
lam = [0.02, 0.08, 0.15, 0.3, 0.45]       # weights for orders 1..5
tabs = []
prev = None
for n in range(1, 6):
    idx = np.zeros(N - n + 1, dtype=np.int64)
    for i in range(n):
        idx = idx * 26 + a[i:N - n + 1 + i]
    cnt = np.bincount(idx, minlength=26 ** n).astype(np.float64).reshape((26,) * n)
    ctx = cnt.sum(axis=-1, keepdims=True)
    p = np.where(ctx > 0, cnt / np.maximum(ctx, 1), 1.0 / 26)
    if prev is None:
        P = (cnt + 1) / (cnt.sum() + 26)
    else:
        w = lam[n - 1] / sum(lam[:n])
        P = w * p + (1 - w) * prev[None, ...]
    tabs.append(P)
    prev = P
np.savez_compressed(sys.argv[2], **{f'L{n+1}': np.log(t).astype(np.float32) for n, t in enumerate(tabs)})
print('chars', N)
