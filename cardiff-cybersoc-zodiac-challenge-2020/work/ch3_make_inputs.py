# Build azsolve inputs for Challenge 3 (Z408 rows 1-8) and the other two 136-symbol
# thirds of the Z408 (rows 9-16, 17-24) used as same-type controls.
# Symbols -> integer codes; spaced version inserts code 999 where the blue lines are.
import sys, json
Z = [l.strip() for l in open(sys.argv[1]) if l.strip()]
P = [l.strip() for l in open(sys.argv[2]) if l.strip()]
div = json.load(open(sys.argv[3]))['rows']
out = sys.argv[4]
codes = {}
def code(c):
    if c not in codes: codes[c] = len(codes) + 1
    return codes[c]
for c in ''.join(Z): code(c)
for part, (a, b) in enumerate([(0, 8), (8, 16), (16, 24)], 1):
    ct = ''.join(Z[a:b]); pt = ''.join(P[a:b])
    open(f'{out}/part{part}_cipher.txt', 'w').write(' '.join(str(code(c)) for c in ct) + '\n')
    open(f'{out}/part{part}_truth.txt', 'w').write(pt.lower() + '\n')
# spaced Challenge 3: space symbol (999) at every drawn divider (row r, after symbol k)
cuts = set()
for r in div:
    for k in r['drawn']:
        cuts.add(17 * (r['row'] - 1) + k)
ct = ''.join(Z[:8]); pt = ''.join(P[:8])
seq, tr = [], []
for i, c in enumerate(ct):
    if i in cuts and i > 0: seq.append('999'); tr.append('_')
    seq.append(str(code(c))); tr.append(pt[i].lower())
open(f'{out}/part1_spaced_cipher.txt', 'w').write(' '.join(seq) + '\n')
open(f'{out}/part1_spaced_truth.txt', 'w').write(''.join(tr) + '\n')
print('dividers used:', len(cuts), 'spaced length', len(seq))
print(''.join(tr))
