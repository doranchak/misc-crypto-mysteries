# Kasiski-style: long repeated bit substrings in a payload; report offsets and distances (in bits)
import sys, numpy as np, collections, math
bits = np.load(sys.argv[1]); N = int(sys.argv[2]); K = int(sys.argv[3])
s = ''.join(map(str, bits[:N]))
pos = collections.defaultdict(list)
for i in range(len(s) - K + 1):
    pos[s[i:i + K]].append(i)
dists = collections.Counter()
reps = [(k, v) for k, v in pos.items() if len(v) > 1]
print('repeated', K, '-bit substrings:', len(reps))
for k, v in reps:
    for a in range(len(v)):
        for b in range(a + 1, len(v)):
            dists[v[b] - v[a]] += 1
print('most common distances', dists.most_common(15))
g = collections.Counter()
for d, c in dists.items():
    for f in range(2, 65):
        if d % f == 0: g[f] += c
print('factor counts', sorted(g.items(), key=lambda t: -t[1])[:15])
# merge to maximal repeats
starts = sorted(set(v[0] for k, v in reps))
print('sample repeats (first occurrence, others):', [(v[0], v[1:4]) for k, v in sorted(reps, key=lambda t: t[1][0])[:15]])
