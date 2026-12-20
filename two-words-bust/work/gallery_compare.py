"""Is the hem stream (32 digits) the MOD-L gallery stream (28 digits) plus 4 extra digits?
Delete every possible set of 4 hem slots, then look for a stride/offset/digit relabelling (the same
family that links the five gallery images) that maps the gallery stream onto the remaining 28."""
import itertools
import numpy as np
H = [int(c) for c in '22232020203333322332210200023000']
G = [int(c) for c in '2332233103000320323030302222']   # gallery star, East-based (mod-l-challenge report)
best = (0, None)
exact = []
Gs = {}
for s in range(1, 28):
    if np.gcd(s, 28) != 1: continue
    for o in range(28):
        Gs[(s, o)] = [G[(s * j + o) % 28] for j in range(28)]
for dele in itertools.combinations(range(32), 4):
    R = [H[i] for i in range(32) if i not in dele]
    for key, g in Gs.items():
        f = {}; ok = 0; bad = 0
        for a, bb in zip(g, R):
            if a in f:
                if f[a] == bb: ok += 1
                else: bad += 1
            else: f[a] = bb; ok += 1
            if bad > 6: break
        if bad == 0 and len(set(f.values())) == len(f):
            exact.append((dele, key, f))
        if ok > best[0] and bad <= 6: best = (ok, (dele, key))
print('exact matches (4 deletions, any stride/offset/relabel):', len(exact))
for e in exact[:10]: print(e)
