"""Unlisted dictionary words (len>=6, any of 8 directions) that are not part of
a listed word's placement; plus cross-puzzle repeated substrings."""
import pickle
from collections import defaultdict
from extract import SCRATCH
from validate import load_lists, DIRS, DNAME

G = pickle.load(open(SCRATCH + '/final_grids.pkl', 'rb'))
P = pickle.load(open(SCRATCH + '/box_placements.pkl', 'rb'))
L = load_lists()
words = set(w.strip().upper() for w in open('/usr/share/dict/words') if w.strip().isalpha() and len(w.strip()) >= 6 and w.strip()[0].islower())
maxlen = max(len(w) for w in words)
hits = []
for pz, rows in G.items():
    R, K = len(rows), len(rows[0])
    listed = set(w.replace('-', '') for w in L[pz]['A'])
    placed = [set(cells) for (start, cells) in [v[0] if False else (v[0], None) for v in []]]
    cellsets = []
    for w, (start, score) in P[pz].items():
        r, c, d = start
        dr, dc = [k for k, v in DNAME.items() if v == d][0]
        cellsets.append(set((r + dr * i, c + dc * i) for i in range(len(w))))
    for r in range(R):
        for c in range(K):
            for dr, dc in DIRS:
                s = ''
                cells = []
                rr, cc = r, c
                while 0 <= rr < R and 0 <= cc < K and len(s) < 16:
                    s += rows[rr][cc]; cells.append((rr, cc))
                    if len(s) >= 6 and s in words and s not in listed:
                        cs = set(cells)
                        if not any(cs <= x for x in cellsets):
                            hits.append((pz, s, (r, c, DNAME[(dr, dc)])))
                    rr += dr; cc += dc
for h in sorted(set(hits), key=lambda t: (-len(t[1]), t[0])):
    print(h)
# cross-puzzle long repeats
def substrings(rows, n):
    out = defaultdict(list)
    R, K = len(rows), len(rows[0])
    lines = rows + [''.join(rows[r][c] for r in range(R)) for c in range(K)]
    for i, l in enumerate(lines):
        for j in range(len(l) - n + 1):
            out[l[j:j + n]].append(i)
    return out
n = 8
seen = defaultdict(list)
for pz, rows in G.items():
    for s in substrings(rows, n):
        seen[s].append(pz)
rep = {s: v for s, v in seen.items() if len(set(v)) > 1}
print('8-letter sequences shared between different puzzles (rows/cols, forward):', len(rep))
for s, v in list(rep.items())[:40]:
    print(' ', s, sorted(set(v)))
