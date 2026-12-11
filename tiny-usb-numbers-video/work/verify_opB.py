import re, glob, sys
sys.path.insert(0, 'work')
from chain import *
def load(cid):
    t = open(glob.glob('source/comment_%s_*' % cid)[0]).read()
    t = re.sub(r'^\D*(Page|Pages)[^:]*:', '', t)
    return [n for n in map(int, re.findall(r'\d+', t)) if 1 <= n <= 26]
op = load('g6p3foh') + load('g6pcjvm') + load('g6pcnrg')
tail = " saw was bleak and dark in time the mind grew with sadness there within the brew of madness the plans of schemes pulled at the reams of the man's most wicked dreams he stood in wa"
K = 40
best = (0, None)
for pad in range(0, 30):
    for padch in 'ab':
        e = encode(padch * pad + tail + 'lls', 'B')
        idx = {}
        for i in range(len(e) - K): idx.setdefault(tuple(e[i:i + K]), []).append(i)
        # anchor op window at several places, extend both ways
        for a in range(60, len(op) - K, 997):
            for j in idx.get(tuple(op[a:a + K]), []):
                s, t = a, j
                while s > 0 and t > 0 and op[s - 1] == e[t - 1]: s -= 1; t -= 1
                u, v = a + K, j + K
                while u < len(op) and v < len(e) and op[u] == e[v]: u += 1; v += 1
                if u - s > best[0]: best = (u - s, (pad, padch, s, u, t, v))
print('longest exact common run', best[0], 'of', len(op), best[1])
