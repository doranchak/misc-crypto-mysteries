"""27-letter (a-z + space) 5-gram table, AZdecrypt 'letters+spaces' layout (27^5 bytes, space = index 26),
quantile-matched to the English+spaces table. Also writes spaced homophonic controls.
usage: build_table27.py WORDS_TXT REF27.bin OUT.bin CTRL_DIR NSYM LEN"""
import sys, re, random, os
import numpy as np
words, ref, out, cdir, nsym, ln = sys.argv[1:7]; nsym, ln = int(nsym), int(ln)
s = re.sub(r'\s+', ' ', open(words).read())
s = re.sub('[^a-z ]', '', s)
a = np.frombuffer(s.encode(), dtype=np.uint8).astype(np.int64)
a = np.where(a == 32, 26, a - 97); N = len(a); n = 5
idx = np.zeros(N - n + 1, dtype=np.int64)
for k in range(n): idx = idx * 27 + a[k:N - n + 1 + k]
c = np.bincount(idx, minlength=27 ** n); nz = c > 0
bh = np.fromfile(ref, dtype=np.uint8); bhv = np.sort(bh[bh > 0])
lc = np.log(c[nz].astype(float)); order = np.argsort(lc, kind='stable'); r = np.empty_like(order); r[order] = np.arange(len(order))
v = np.zeros(27 ** n, dtype=np.uint8); v[nz] = bhv[np.minimum((r / (len(r) - 1) * (len(bhv) - 1)).astype(int), len(bhv) - 1)]
v.tofile(out); print(out, 'chars', N, 'nonzero', int(nz.sum()))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/work')
from stats import homophonic
rng = random.Random(3)
for k in range(3):
    st = rng.randrange(0, N - ln * 2); pt = s[st:st + ln].strip().replace(' ', '_')
    while len(pt) < ln: pt += '_'
    pt = pt[:ln]; ct = homophonic(pt, nsym, rng)
    open(f'{cdir}/ctrl_cs27_{k}.txt', 'w').write(' '.join(map(str, ct)) + '\n')
    open(f'{cdir}/ctrl_cs27_{k}_truth.txt', 'w').write(pt + '\n')
