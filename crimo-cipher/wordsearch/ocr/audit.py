"""Audit: per class, the cells with the lowest CNN confidence (min over both
photos) are shown side by side for visual confirmation."""
import pickle
from collections import defaultdict
from extract import SCRATCH
from review import pairs_montage
from final import kpair

G = pickle.load(open(SCRATCH + '/final_grids.pkl', 'rb'))
N = pickle.load(open(SCRATCH + '/cnn.pkl', 'rb'))
per = defaultdict(list)
for pz, rows in G.items():
    kA, kB = kpair(pz)
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            ps = []
            for k in (kA, kB):
                a = N[(k, pz, r, c)]
                ps.append(a[1] if a[0] == ch else (a[3] if a[2] == ch else 0.0))
            per[ch].append((min(ps), pz, r, c))
import sys
n = int(sys.argv[1]) if len(sys.argv) > 1 else 16
items = []
for ch in sorted(per):
    lst = sorted(per[ch])[:n]
    print(ch, len(per[ch]), 'lowest p: %.2f' % lst[0][0])
    for p, pz, r, c in lst:
        items.append((pz, r, c, '%s P%d %d,%d %.2f' % (ch, pz, r, c, p)))
for i in range(0, len(items), 72):
    pairs_montage(items[i:i + 72], SCRATCH + '/audit_%d.png' % (i // 72), cols=8, cell=70)
print(len(items))
