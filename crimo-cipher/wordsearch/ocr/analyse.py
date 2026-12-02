"""Oddity checks on the final grids: placements, directions, leftover (filler)
letters, letter statistics, repeated material, unlisted dictionary words."""
import pickle
from collections import Counter
from validate import load_lists, find, DIRS, DNAME
from extract import SCRATCH

G = pickle.load(open(SCRATCH + '/final_grids.pkl', 'rb'))
L = load_lists()

place = {}
dirs = Counter()
for pz in sorted(G):
    rows = G[pz]
    covered = set()
    pl = {}
    for w in L[pz]['A']:
        ex, best = find(rows, w)
        if not ex:
            ex, best = find(rows, w.replace('-', ''))
        # choose a placement: prefer one not fully contained in a longer listed word
        pl[w] = ex
    # resolve ambiguous placements: drop placements that are subsets of another word's chosen cells
    chosen = {}
    for w, ex in sorted(pl.items(), key=lambda t: -len(t[0])):
        if len(ex) == 1:
            chosen[w] = ex[0]
    for w, ex in pl.items():
        if w in chosen:
            continue
        occupied = set()
        for v in chosen.values():
            occupied |= set(v[1])
        cand = [e for e in ex if not set(e[1]) <= occupied] or ex
        chosen[w] = cand[0]
    for w, (start, cells) in chosen.items():
        covered |= set(cells)
        dirs[start[2]] += 1
    place[pz] = chosen
    R, K = len(rows), len(rows[0])
    left = ''.join(rows[r][c] for r in range(R) for c in range(K) if (r, c) not in covered)
    print('P%d %dx%d covered %d/%d leftover=%s' % (pz, R, K, len(covered), R * K, left[:80] + ('...' if len(left) > 80 else '')))
print('directions', dirs)
pickle.dump(place, open(SCRATCH + '/placements.pkl', 'wb'))

# letter stats: word cells vs filler cells
wc, fc = Counter(), Counter()
for pz, rows in G.items():
    cov = set()
    for start, cells in place[pz].values():
        cov |= set(cells)
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            (wc if (r, c) in cov else fc)[ch] += 1
print('filler letters', sum(fc.values()), sorted(fc.items()))
print('word letters', sum(wc.values()))
import math
n = sum(v for k, v in fc.items() if k != '-')
exp = n / 26
chi = sum((fc.get(ch, 0) - exp) ** 2 / exp for ch in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ')
print('filler chi2 vs uniform (25 df): %.1f' % chi)
