# Enumerate pigpen-style key families over the transcription and score each decoding with word frequencies.
# Symbol = (cell, dots).  Grid cells (by where they sit in a tic-tac-toe grid, row-major):
#   0 = ⌟ (top-left)  1 = ⊔ (top-middle)  2 = ⌞ (top-right)
#   3 = ⊐ (mid-left)  4 = □ (centre)      5 = ⊏ (mid-right)
#   6 = ⌝ (bot-left)  7 = ⊓ (bot-middle)  8 = ⌜ (bot-right)
# X cells: 'T' = V (top), 'R' = < (right), 'B' = Λ (bottom), 'L' = > (left)
import sys, math, itertools, json
WORDS = sys.argv[1]; OUT = sys.argv[2]
freq = {}
for i, line in enumerate(open(WORDS)):
    w, c = line.split('\t'); freq[w.upper()] = int(c)
TOT = sum(freq.values())
def wscore(w):
    return math.log10(freq[w] / TOT) if w in freq else -12.0
L1 = [(2,1),(1,2),(6,2),(0,1),'-',(6,2),(4,1),(5,2),(5,2),(8,2)]
L2 = [(1,2),(8,2),(2,1),('B',2),(2,1),(5,2),'.',(6,1),(7,1)]
TOKENS = L1 + [' '] + L2
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
# grid orders: the 8 symmetries of row-major numbering + boustrophedon
base = [[0,1,2],[3,4,5],[6,7,8]]
def syms(g):
    out = []
    cur = g
    for r in range(4):
        out.append(cur); out.append([row[::-1] for row in cur])
        cur = [list(x) for x in zip(*cur[::-1])]
    return out
orders = {}
names = ['rows', 'rows-mirror', 'rot90', 'rot90-mirror', 'rot180', 'rot180-mirror', 'rot270', 'rot270-mirror']
for nm, g in zip(names, syms(base)):
    # g[r][c] = rank of the cell at (r,c)
    orders[nm] = {r*3+c: g[r][c] for r in range(3) for c in range(3)}
orders['boustrophedon'] = {0:0,1:1,2:2,5:3,4:4,3:5,6:6,7:7,8:8}
orders['columns-boustro'] = {0:0,3:1,6:2,7:3,4:4,1:5,2:6,5:7,8:8}
xperms = list(itertools.permutations('TRBL'))
def decode(f):
    out = []
    for t in TOKENS:
        if isinstance(t, str): out.append(t); continue
        k = f(t); out.append(A[k] if k is not None and 0 <= k < 26 else '?')
    return ''.join(out)
res = []
for on, od in orders.items():
    for xp in xperms:
        xr = {c: i for i, c in enumerate(xp)}
        fams = {
          '2 letters per cell (1 dot, 2 dots); X after grid': lambda t: (2*od[t[0]] + t[1]-1) if t[0] in od else 18 + 2*xr[t[0]] + t[1]-1,
          '1-dot grid A-I, 2-dot grid J-R, 1-dot X S-V, 2-dot X W-Z': lambda t: ((t[1]-1)*9 + od[t[0]]) if t[0] in od else 18 + (t[1]-1)*4 + xr[t[0]],
          '1-dot grid, 1-dot X, 2-dot grid, 2-dot X': lambda t: ((t[1]-1)*13 + od[t[0]]) if t[0] in od else (t[1]-1)*13 + 9 + xr[t[0]],
          '3 letters per cell, dot count = position (Rosicrucian-style)': lambda t: (3*od[t[0]] + t[1]-1) if t[0] in od else None,
        }
        for fn, f in fams.items():
            txt = decode(f)
            toks = [w for w in txt.replace('-', ' ').replace('.', ' ').split()]
            s = sum(wscore(w) for w in toks)
            res.append({'score': round(s, 2), 'family': fn, 'grid_order': on, 'x_order': ''.join(xp), 'text': txt})
# dedupe identical texts
seen = {}; uniq = []
for r in sorted(res, key=lambda r: -r['score']):
    if (r['family'], r['text']) in seen: continue
    seen[(r['family'], r['text'])] = 1; uniq.append(r)
json.dump(uniq, open(OUT, 'w'), indent=1, ensure_ascii=False)
print(len(res), 'keys tried,', len(uniq), 'distinct decodings')
best = {}
for r in uniq:
    best.setdefault(r['family'], []).append(r)
for fn, rs in best.items():
    print('%-62s best score %.1f  (%s / X %s)' % (fn, rs[0]['score'], rs[0]['grid_order'], rs[0]['x_order']))
