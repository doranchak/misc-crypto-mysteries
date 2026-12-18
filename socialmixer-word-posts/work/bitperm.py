"""Test whether value = bit-permutation of alphabetical rank (blocks of the sorted list shuffled)."""
import sys, json, itertools, collections
sys.path.insert(0, 'work')
from smcode import *
import numpy as np
msgs = load_messages(sys.argv[1]); val = json.load(open(sys.argv[2]))
c = collections.Counter(w for m in msgs for f in m['fields'] for w in f)
vocab = [w for w in c if 3 <= len(w) <= 4 and w.isalpha() and w[0].lower() in 'abcdefghij']
srt = sorted(vocab, key=lambda w: (w.lower(), w))
r = {w: i for i, w in enumerate(srt)}
print('vocab', len(srt))
W = [w for w in val if w in r]
V = np.array([val[w] for w in W]); R = np.array([r[w] for w in W], float) * 4096 / len(srt)
best = []
for perm in itertools.permutations(range(4, 12)):
    # new bit k (k>=4) takes old bit perm[k-4]
    idx = V & 15
    for k, src in enumerate(perm):
        idx = idx | (((V >> src) & 1) << (k + 4))
    err = np.abs(idx - R).mean()
    best.append((err, perm))
best.sort()
for e, p in best[:10]: print(round(e, 1), p)
idp = tuple(range(4, 12)); print('identity', [round(e,1) for e, p in best if p == idp])
