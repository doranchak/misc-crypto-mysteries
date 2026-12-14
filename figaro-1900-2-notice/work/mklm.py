"""Build a 27-char (a-z + space) 4-gram log-prob table from French+English Gutenberg texts.
usage: python3.11 -I mklm.py <out.bin> <text files...>   (writes float32 27^4 table, interpolated)"""
import sys, re, unicodedata
import numpy as np
out = sys.argv[1]
def norm(t):
    t = t.replace('œ','oe').replace('Œ','oe').replace('æ','ae')
    t = unicodedata.normalize('NFKD', t)
    t = ''.join(c for c in t if not unicodedata.combining(c)).lower()
    t = re.sub(r'[^a-z]+', ' ', t)
    return t
buf = []
for f in sys.argv[2:]:
    t = open(f, encoding='utf-8', errors='ignore').read()
    a = t.find('*** START'); b = t.find('*** END')
    if a > 0: t = t[t.find('\n', a)+1: b if b > 0 else None]
    buf.append(norm(t))
s = ' '.join(buf)
s = re.sub(' +', ' ', s)
x = np.frombuffer(s.encode(), dtype=np.uint8).astype(np.int64)
x = np.where(x == 32, 26, x - 97)
N = 27
def counts(n):
    idx = np.zeros(len(x)-n+1, dtype=np.int64)
    for k in range(n): idx = idx*N + x[k:len(x)-n+1+k]
    return np.bincount(idx, minlength=N**n).astype(np.float64)
c1, c2, c3, c4 = counts(1), counts(2), counts(3), counts(4)
p1 = (c1+1)/(c1.sum()+N)
def cond(cn, cprev, plow, n):
    cn = cn.reshape(-1, N); ctx = cn.sum(1, keepdims=True)
    lam = ctx/(ctx+5.0)
    ml = np.divide(cn, ctx, out=np.zeros_like(cn), where=ctx > 0)
    return lam*ml + (1-lam)*plow.reshape(-1, N)[np.arange(cn.shape[0]) % (N**(n-2)) if n > 2 else np.zeros(cn.shape[0], dtype=int)]
p2 = cond(c2, c1, p1, 2)                        # (27,27)
p3 = cond(c3, c2, p2, 3)                        # (729,27): context ab -> back off to p2[b]
p4 = cond(c4, c3, p3, 4)                        # (19683,27): context abc -> p3[bc]
np.log(p4).astype(np.float32).tofile(out)
print('chars', len(x), 'table', p4.shape)
