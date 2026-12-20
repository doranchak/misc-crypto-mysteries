"""Assemble the repeating master digit sequence from OCR fragments via a k-mer graph."""
import json, sys, collections
frags = []
for t in json.load(open(sys.argv[1])):
    for l in t['lines']:
        if len(l) >= 20: frags.append(l)
K = int(sys.argv[2]) if len(sys.argv) > 2 else 12
cnt = collections.Counter()
for f in frags:
    for i in range(len(f) - K + 1): cnt[f[i:i+K]] += 1
good = {k: c for k, c in cnt.items() if c >= 3}
print('frags', len(frags), 'kmers', len(cnt), 'good', len(good))
# successor map
succ = collections.defaultdict(list)
for k in good:
    for d in '0123456789':
        n = k[1:] + d
        if n in good: succ[k].append(n)
branch = sum(1 for k in good if len(succ[k]) > 1)
dead = sum(1 for k in good if len(succ[k]) == 0)
print('branching', branch, 'dead ends', dead)
# walk from the most common kmer choosing highest-count successor
start = max(good, key=good.get)
seq = start; cur = start; seen = {start: 0}
while True:
    if not succ[cur]: print('dead end at len', len(seq)); break
    nxt = max(succ[cur], key=lambda n: good[n])
    if nxt in seen:
        print('cycle closed: period', len(seq) - K + 1 - seen[nxt]); break
    seen[nxt] = len(seq) - K + 1
    seq += nxt[-1]; cur = nxt
print(len(seq))
open(sys.argv[3], 'w').write(seq)
