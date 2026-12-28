"""Verify the decode against the Asimov line, locate the slip, and write per-letter pair tables.
Usage: python3.11 -I work/verify_and_tables.py <folder>"""
import sys, json, collections
F = sys.argv[1]; sys.path.insert(0, F + '/work')
from codec import decode, dec_pair, pairs_for, CONS, VOW, ALPHA
l1, l2 = open(F + '/src/reddit-saved-page/ciphertext.txt').read().split()[:2]
quote = ("It is the obvious which is so difficult to see most of the time. People say 'It's as plain as the nose "
         "on your face.' But how much of the nose on your face can you see, unless someone holds a mirror up to you?")
Qs = ''.join(c for c in quote.upper() if c in ALPHA)
P = decode(l1, l2)
diff = [i for i, (a, b) in enumerate(zip(P, Qs)) if a != b]
print('len', len(P), len(Qs), 'mismatches', [(i, l1[i]+l2[i], P[i], Qs[i]) for i in diff])
fixed = l1[:37] + 'G' + l1[38:]
print('with G at 37:', decode(fixed, l2) == Qs)
seq = collections.defaultdict(list)
for i, (s, k) in enumerate(zip(fixed, l2)):
    p, r = dec_pair(s, k); seq[p].append((i, s, k, r))
out = {}
for p in sorted(seq):
    usedk = [k for _, s, k, r in seq[p]]
    allp = pairs_for(p)
    out[p] = {'count': len(seq[p]), 'pairs': [s+k+('*' if r == 'shift' else '') for _, s, k, r in seq[p]],
              'positions': [i for i, *_ in seq[p]], 'distinct_instr': len(set(usedk)),
              'unused': [s+k for s, k in allp if (s, k) not in {(s2, k2) for _, s2, k2, _ in seq[p]}]}
    print(p, out[p]['count'], 'distinct', out[p]['distinct_instr'], ' '.join(out[p]['pairs']))
json.dump({'plaintext': P, 'quote_letters': Qs, 'mismatch_positions': diff, 'per_letter': out},
          open(F + '/results/decode_check.json', 'w'), indent=1)
open(F + '/results/plaintext.txt', 'w').write(P + '\n')
