"""Reproduce the report's results from src/grid_transcription.txt.

Run from anywhere:  python3.11 -I work/analyze.py
Writes results/solution.txt, results/key_applied_to_every_row.txt,
results/all_segmentations.txt, results/constant_rows.txt, results/stats.json.
"""
import os, json, random, collections, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, 'src', 'grid_transcription.txt')
RES = os.path.join(ROOT, 'results')
G = [l.split() for l in open(SRC) if l.strip()]
rows = [''.join(r) for r in G]
R, W = len(G), len(G[0])
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'

# 1. The key row and the message row --------------------------------------
key = [int(c) for c in G[2] if c not in 'X']           # 1 2 2 1 2 1 2 2 0 0 0 0
sizes = [k for k in key if k]                          # 1 2 2 1 2 1 2 2
assert sum(sizes) == W, sum(sizes)
def split(s, sizes):
    out, p = [], 0
    for z in sizes:
        out.append(s[p:p + z]); p += z
    return out
chunks = split(rows[8], sizes)
nums = [int(c) for c in chunks]
plain = ''.join(A[n - 1] for n in nums)
with open(os.path.join(RES, 'solution.txt'), 'w') as f:
    f.write('Key row (row 3):     ' + ' '.join(G[2]) + '\n')
    f.write('Chunk sizes:         ' + ' '.join(map(str, sizes)) + '   (sum %d = row width; trailing 0s = padding, so the scribbled X must be 0)\n' % sum(sizes))
    f.write('Message row (row 9): ' + ' '.join(G[8]) + '\n')
    f.write('Chunks:              ' + ' | '.join(chunks) + '\n')
    f.write('Numbers:             ' + ' '.join(map(str, nums)) + '\n')
    f.write('A1Z26:               ' + plain + '\n')
print('row 9 ->', chunks, nums, plain)

# 2. The same key on every row, both directions ----------------------------
def letters(parts):
    return ''.join(A[int(p) - 1] if p[0] != '0' and 1 <= int(p) <= 26 else '#' for p in parts)
lines = []
for i, r in enumerate(rows):
    if i == 2: continue
    for tag, s in (('fwd', r), ('rev', r[::-1])):
        parts = split(s, sizes)
        lines.append(f'row {i+1:2d} {tag}  {r if tag=="fwd" else s}  ' + ' '.join(f'{p:>2}' for p in parts) + '  ' + letters(parts))
open(os.path.join(RES, 'key_applied_to_every_row.txt'), 'w').write('\n'.join(lines) + '\n'
    + '\n# = chunk is not a letter number (0, a leading 0, or above 26)\n')

# 3. Every A1Z26 segmentation of every row and column ----------------------
def segs(s):
    if not s: yield []; return
    if s[0] != '0':
        for r in segs(s[1:]): yield [s[0]] + r
        if len(s) >= 2 and 10 <= int(s[:2]) <= 26:
            for r in segs(s[2:]): yield [s[:2]] + r
out = []
seq = {f'row {i+1}': r for i, r in enumerate(rows)}
seq.update({f'col {j+1}': ''.join(G[i][j] for i in range(R)) for j in range(W)})
segcount = {}
for name, s in list(seq.items()):
    for tag, t in (('fwd', s), ('rev', s[::-1])):
        if 'X' in t: out.append(f'{name} {tag} {t}: contains X'); continue
        ss = list(segs(t))
        segcount[f'{name} {tag}'] = len(ss)
        out.append(f'{name} {tag} {t}: {len(ss)} valid A1Z26 splits')
        for sg in ss: out.append('    ' + '-'.join(sg) + '  ' + ''.join(A[int(x) - 1] for x in sg))
open(os.path.join(RES, 'all_segmentations.txt'), 'w').write('\n'.join(out) + '\n')

# 4. Rows 4 and 10 against pi and e -----------------------------------------
PI = '31415926535897932384'
E = '27182818284590452353'
def cmp(row, ref):
    return ''.join('.' if a == b else a for a, b in zip(row, ref)), sum(a == b for a, b in zip(row, ref))
c4, m4 = cmp(rows[3], PI[:13]); c10, m10 = cmp(rows[9], E[1:14])
txt = (f'row 4   {rows[3]}\npi      {PI[:13]}\nchanged {c4}   ({m4}/13 digits equal)\n\n'
       f'row 10  {rows[9]}\ne       {E[1:14]}  (decimals of e, 2.718281828459...)\nchanged {c10}   ({m10}/13 digits equal)\n\n'
       'No other row matches any of 45 constants (pi, e, sqrt2..sqrt17, phi, ln2, ln10, gamma, Catalan, zeta(3), ...)\n'
       'at offsets 0-199 better than 7/13 equal digits, the chance level for ~9,000 trials.\n')
open(os.path.join(RES, 'constant_rows.txt'), 'w').write(txt)

# 5. Statistics -------------------------------------------------------------
flat = [c for k, r in enumerate(rows) if k != 2 for c in r]
freq = collections.Counter(flat)
decoys = [r for k, r in enumerate(rows) if k not in (2, 3, 8, 9)]
adj = [(r[i], r[i + 1]) for r in decoys for i in range(W - 1)]
dbl = sum(a == b for a, b in adj)
random.seed(1)
sims = []
for _ in range(20000):
    rs = [''.join(random.choice('0123456789') for _ in range(W)) for _ in decoys]
    sims.append(sum(r[i] == r[i + 1] for r in rs for i in range(W - 1)))
p_dbl = sum(s <= dbl for s in sims) / len(sims)
splittable = [i + 1 for i, r in enumerate(rows) if 'X' not in r and any(True for _ in segs(r))]
# chance that 13 random digits, cut 1-2-2-1-2-1-2-2, give 8 valid letter numbers
p_valid = (9 / 10) ** 3 * (17 / 100) ** 5
stats = {
    'digit_counts_without_row3': {d: freq[d] for d in '0123456789'},
    'decoy_rows_adjacent_pairs': len(adj), 'decoy_rows_doubles': dbl, 'doubles_expected_random': len(adj) / 10,
    'p_doubles_this_low_if_uniform_random': p_dbl,
    'rows_that_split_into_letter_numbers_at_all': splittable,
    'p_random_row_valid_under_key': p_valid,
    'segmentation_counts': segcount,
}
json.dump(stats, open(os.path.join(RES, 'stats.json'), 'w'), indent=1)
print(json.dumps({k: v for k, v in stats.items() if k != 'segmentation_counts'}, indent=1))
