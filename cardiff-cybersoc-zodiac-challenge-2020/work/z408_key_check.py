# Challenge 3: derive the Z408 key from the full 408 cipher + plaintext, check it is
# one-to-one per symbol, and apply it to rows 1-8 (= the Vallejo Times-Herald third).
import sys, collections, json
ct = [l.strip() for l in open(sys.argv[1]) if l.strip()]
pt = [l.strip() for l in open(sys.argv[2]) if l.strip()]
C, P = ''.join(ct), ''.join(pt)
assert len(C) == len(P) == 408
key = collections.defaultdict(collections.Counter)
for c, p in zip(C, P): key[c][p] += 1
amb = {c: dict(v) for c, v in key.items() if len(v) > 1}
print('symbols in Z408:', len(key), 'ambiguous symbols in this transcription:', amb)
K = {c: v.most_common(1)[0][0] for c, v in key.items()}
rows = ct[:8]
sub = ''.join(rows)
print('excerpt: %d symbols, %d distinct' % (len(sub), len(set(sub))))
dec = [''.join(K[c] for c in r) for r in rows]
for r, d in zip(rows, dec): print(r, d)
json.dump(dict(rows=rows, plain=dec, key=K, distinct=len(set(sub))), open(sys.argv[3], 'w'), indent=1)
