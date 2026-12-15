# Challenge 2 (7x7 "grille cypher"): test candidate grilles on the letter grid.
# The X-shaped grille (both diagonals = two overlapping bars) read in normal
# row-by-row order gives XMARKSTHESPOT. Also lists what other simple masks give
# and counts all row-major embeddings of the phrase as a control.
import json, sys, itertools
G = ["xghngtm", "gahfyrh", "fvkrstr", "hijtvhj", "bbhnekj", "ositipo", "ojresat"]
N = 7
def read(cells): return ''.join(G[r][c] for r, c in sorted(cells))
masks = {
    'X (both diagonals)': {(i, i) for i in range(N)} | {(i, N - 1 - i) for i in range(N)},
    'main diagonal': {(i, i) for i in range(N)},
    'anti-diagonal': {(i, N - 1 - i) for i in range(N)},
    'plus (+) middle row/col': {(3, i) for i in range(N)} | {(i, 3) for i in range(N)},
    'border ring': {(r, c) for r in range(N) for c in range(N) if r in (0, 6) or c in (0, 6)},
    'checkerboard (r+c even)': {(r, c) for r in range(N) for c in range(N) if (r + c) % 2 == 0},
}
out = {}
for k, m in masks.items():
    s = read(m); out[k] = s
    print('%-26s %2d cells  %s' % (k, len(m), s.upper()))
X = masks['X (both diagonals)']
rest = read({(r, c) for r in range(N) for c in range(N)} - X)
print('letters NOT under the X (filler):', rest.upper())
# all row-major embeddings of the phrase
target = 'xmarksthespot'
flat = [(r, c, G[r][c]) for r in range(N) for c in range(N)]
cnt = 0; sols = []
def rec(i, start, chosen):
    global cnt
    if i == len(target):
        cnt += 1; sols.append(list(chosen)); return
    for k in range(start, len(flat)):
        if flat[k][2] == target[i]:
            chosen.append(flat[k][:2]); rec(i + 1, k + 1, chosen); chosen.pop()
rec(0, 0, [])
print('row-major embeddings of XMARKSTHESPOT in the grid:', cnt)
xs = sorted(X)
print('the X grille is one of them:', xs in [sorted(s) for s in sols])
json.dump(dict(grid=G, masks=out, filler=rest, embeddings=cnt), open(sys.argv[1], 'w'), indent=1)
