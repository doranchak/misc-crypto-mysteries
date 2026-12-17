"""Null for the alignment rule: run iso_clusters on random no-double sequences with the
eye-message lengths (no shared text). Counts clusters found purely by chance."""
import sys, os, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alignments as A
from noita import NAMES
real = len(A.build()[1])
random.seed(3); counts = []
for t in range(20):
    fake = {}
    for n in NAMES:
        L = len(A.M[n]); s = [random.randrange(83)]
        while len(s) < L:
            x = random.randrange(83)
            if x != s[-1]: s.append(x)
        fake[n] = s
    saved = dict(A.M); A.M.clear(); A.M.update(fake)
    counts.append(len(A.build()[1]))
    A.M.clear(); A.M.update(saved)
print('real clusters', real, 'null clusters per run', counts, 'mean', sum(counts)/len(counts))
json.dump(dict(real=real, null=counts), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'alignments_null.json'), 'w'))
