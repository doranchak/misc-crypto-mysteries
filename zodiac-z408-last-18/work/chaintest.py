"""'Pull-down' staircase test: longest run of consecutive columns of a row whose symbols each
occur in the SAME column of an earlier row, with the source row changing by at most D between
neighbouring columns (D=1: a vertical/diagonal staircase).  Row 24 vs genuine rows vs simulation."""
import sys, os, json, random, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from z408lib import *
R = ROWS
def chain(row, earlier, D=1):
    S = [{r for r, e in enumerate(earlier) if e[c] == row[c]} for c in range(17)]
    best = (0, None); prev = {}          # prev: source row -> (run length, path)
    for c in range(17):
        cur = {}
        for r in S[c]:
            cands = [(L, p) for q, (L, p) in prev.items() if abs(q - r) <= D]
            L, p = max(cands, default=(0, []), key=lambda x: x[0])
            cur[r] = (L + 1, p + [(r + 1, c + 1)])
            if L + 1 > best[0]: best = (L + 1, cur[r][1])
        prev = cur
    return best
obs = {D: chain(R[23], R[:23], D) for D in (0, 1, 2)}
print('row 24:', obs)
gen = {D: {r + 1: chain(R[r], R[:r], D)[0] for r in range(1, 23)} for D in (0, 1, 2)}
for D in (0, 1, 2): print('genuine rows D=%d' % D, gen[D])
random.seed(17)
letters = re.sub('[^A-Z]', '', open(os.path.join(HERE, '..', '..', 'zodiac-z32-cipher', 'data', 'zodiac-letters-combined.txt')).read().upper())
grams = {BODY_P[i:i+12] for i in range(len(BODY_P) - 11)}
mask = [True] * len(letters)
for i in range(len(letters) - 11):
    if letters[i:i+12] in grams:
        for k in range(i, i + 12): mask[k] = False
letters = ''.join(c if k else '#' for c, k in zip(letters, mask))
NS = int(os.environ.get('NS', 100000)); dist = {D: collections.Counter() for D in (0, 1, 2)}; n = 0
while n < NS:
    j = random.randrange(len(letters) - 17); pt = letters[j:j+17]
    if any(ch not in HOMS for ch in pt): continue
    row = ''.join(random.choice(HOMS[ch]) for ch in pt); n += 1
    for D in (0, 1, 2): dist[D][chain(row, R[:23], D)[0]] += 1
res = {'obs': {D: obs[D] for D in obs}, 'genuine': gen, 'sim_n': NS,
       'sim': {D: dict(sorted(dist[D].items())) for D in dist},
       'p': {D: sum(v for k, v in dist[D].items() if k >= obs[D][0]) / NS for D in dist}}
print({D: res['sim'][D] for D in res['sim']}); print('p', res['p'])
json.dump(res, open(os.path.join(HERE, 'results', 'chaintest.json'), 'w'))
