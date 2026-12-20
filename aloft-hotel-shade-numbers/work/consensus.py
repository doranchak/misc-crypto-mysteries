"""Per-position vote over all OCR words (mapped to the master cycle without indels).
Words whose Hamming distance suggests an indel are skipped. Prints weak/disagreeing positions."""
import json, sys, collections
lines = json.load(open(sys.argv[1])); M = open(sys.argv[2]).read().strip(); P = len(M)
votes = [collections.Counter() for _ in range(P)]
used = skipped = 0
for l in lines:
    for w in l['words']:
        t = w['text']
        if w['ham'] > max(2, len(t) // 8): skipped += 1; continue
        used += 1
        for i, ch in enumerate(t): votes[(w['off'] + i) % P][ch] += 1
print('words used', used, 'skipped', skipped)
cons = ''.join(v.most_common(1)[0][0] if v else '?' for v in votes)
print('consensus == master:', cons == M)
cov = [sum(v.values()) for v in votes]
print('coverage min/median/max', min(cov), sorted(cov)[P // 2], max(cov))
for i, v in enumerate(votes):
    top, n = v.most_common(1)[0]
    tot = sum(v.values())
    if top != M[i] or n / tot < 0.8:
        print(i, M[i], dict(v))
if len(sys.argv) > 3: open(sys.argv[3], 'w').write(cons)
