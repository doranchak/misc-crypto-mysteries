"""p38sa.py: puzzle 38 pairs = hex bytes with the 16 hex digits replaced by letters; SA over the digit assignment."""
import sys, os, random, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from common import Q
toks = open(os.path.join(os.path.dirname(__file__), '..', 'results', 'p38_transcription.txt')).read().split()
syms = sorted(set(''.join(toks)))
assert len(syms) == 16, syms
def decode(m):
    return ''.join(chr(m[a] * 16 + m[b]) for a, b in toks)
def score(m):
    s = decode(m); pen = 0
    for ch in s:
        o = ord(ch)
        if ch.isalpha() and o < 128: continue
        if ch in ' \n.,\'-!?': continue
        pen += 1
    t = ''.join(ch.upper() if ch.isalpha() and ord(ch) < 128 else ' ' for ch in s)
    q = 0; n = 0
    for w in t.split():
        a = [ord(c) - 65 for c in w]
        for i in range(len(a) - 3): q += Q[a[i], a[i+1], a[i+2], a[i+3]]; n += 1
    return (q + 11.5 * n) / 10 - 3.0 * pen
best_all = (-1e9, None)
for restart in range(int(sys.argv[1]) if len(sys.argv) > 1 else 30):
    rnd = random.Random(restart)
    digits = list(range(16)); rnd.shuffle(digits)
    m = dict(zip(syms, digits))
    # fix q=0, y=2
    for s_, d in (('q', 0), ('y', 2)):
        other = [k for k, v in m.items() if v == d][0]; m[other], m[s_] = m[s_], d
    cur = score(m); T = 2.0
    for it in range(20000):
        a, b = rnd.sample([s for s in syms if s not in 'qy'], 2)
        m[a], m[b] = m[b], m[a]
        sc = score(m)
        if sc >= cur or rnd.random() < math.exp((sc - cur) / T): cur = sc
        else: m[a], m[b] = m[b], m[a]
        T = max(0.02, T * 0.9997)
    if cur > best_all[0]: best_all = (cur, dict(m))
    print(restart, round(cur, 3), ''.join('%s=%X ' % (k, m[k]) for k in syms))
    print('   ', repr(decode(m)[:90]))
print('BEST', round(best_all[0], 3), ''.join('%s=%X ' % (k, best_all[1][k]) for k in syms))
