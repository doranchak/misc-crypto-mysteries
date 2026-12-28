import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import numpy as np, gzip
base = os.path.expanduser('~/projects/github/azdecrypt-louiehelm/AZdecrypt/N-grams/')
B = np.frombuffer(gzip.open(base + '2-grams_english_jarlve_reddit_v1912.gz').read(), dtype=np.uint8).astype(float).reshape(26, 26)
def offscore(s, d):
    a = [ord(c) - 97 for c in s]
    v = [B[a[i], a[i + d]] for i in range(len(a) - d)]
    return np.mean(v)
for k, sh in (('1', 9), ('2', 12), ('3', 12)):
    s = caesar(CT[k], sh); n = len(s)
    sc = [(offscore(s, d), d) for d in range(1, n // 2)]
    m = np.mean([x for x, _ in sc]); sd = np.std([x for x, _ in sc])
    top = sorted(sc, reverse=True)[:10]
    print('Cipher', k, 'mean %.2f sd %.2f' % (m, sd), [(d, round((x - m) / sd, 1)) for x, d in top])
    # also reverse-direction (d negative = same as forward pair reversed)
    sr = s[::-1]
    sc = [(offscore(sr, d), d) for d in range(1, n // 2)]
    top = sorted(sc, reverse=True)[:6]
    print('   reversed pairs', [(d, round((x - m) / sd, 1)) for x, d in top])
