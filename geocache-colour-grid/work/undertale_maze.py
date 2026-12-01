"""Test the r/codes suggestion that the grid is Undertale's Multicolor Tile Puzzle.

Rules (undertale.wiki/w/Multicolor_Tile_Puzzle): red = wall; yellow = pushes you back; blue = pushed back if it
touches a yellow tile (electrified water) or if you smell of orange (piranhas); orange = you smell of orange;
purple = slides you one more tile in the same direction and makes you smell of lemon; green and pink (white
here) = free.  For every rule variant, search for an edge-to-edge crossing with BFS over (cell, scent).
Run: /opt/homebrew/bin/python3.11 work/undertale_maze.py
"""
import itertools, json, os
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(HERE, 'solution.json')))['grid']
H, W = len(G), len(G[0])
D = {'N': (-1, 0), 'S': (1, 0), 'E': (0, 1), 'W': (0, -1)}
inb = lambda r, c: 0 <= r < H and 0 <= c < W

def make_step(electric=True, diag=False, slide=True, yellow_block=True, orange_blue=True):
    def adj_yellow(r, c):
        nb = [(-1, 0), (1, 0), (0, 1), (0, -1)] + ([(-1, -1), (-1, 1), (1, -1), (1, 1)] if diag else [])
        return any(inb(r + a, c + b) and G[r + a][c + b] == 'Y' for a, b in nb)
    def step(r, c, fl, d):
        a, b = D[d]; nr, nc = r + a, c + b
        if not inb(nr, nc): return ('OUT', nr, nc, fl)
        t = G[nr][nc]
        if t == 'R' or (t == 'Y' and yellow_block): return None
        if t == 'B':
            if (electric and adj_yellow(nr, nc)) or (orange_blue and fl == 'O'): return None
            return (nr, nc, fl)
        if t == 'O': return (nr, nc, 'O')
        if t == 'P':
            if slide:
                res = step(nr, nc, 'L', d)
                return (nr, nc, 'L') if res is None else res
            return (nr, nc, 'L')
        return (nr, nc, fl)
    return step

def crossings(step):
    found = []
    for a, b in [('W', 'E'), ('E', 'W'), ('N', 'S'), ('S', 'N')]:
        ent = {'W': [((r, -1), 'E') for r in range(H)], 'E': [((r, W), 'W') for r in range(H)],
               'N': [((-1, c), 'S') for c in range(W)], 'S': [((H, c), 'N') for c in range(W)]}[a]
        for (r, c), d in ent:
            res = step(r, c, '-', d)
            if not res or res[0] == 'OUT': continue
            q = deque([res]); seen = {res}
            while q:
                st = q.popleft()
                for dd in 'NSEW':
                    x = step(*st, dd)
                    if x is None: continue
                    if x[0] == 'OUT':
                        nr, nc = x[1], x[2]
                        if {'N': nr < 0, 'S': nr >= H, 'E': nc >= W, 'W': nc < 0}[b]:
                            found.append((a, b, (r, c), st[:2]))
                        continue
                    if x not in seen: seen.add(x); q.append(x)
    return found

if __name__ == '__main__':
    print('walkable map under the standard rules (# = wall, yellow, or electrified blue):')
    step = make_step()
    for r in range(H):
        print('  ', ''.join('#' if G[r][c] in 'RY' or (G[r][c] == 'B' and any(
            inb(r + a, c + b) and G[r + a][c + b] == 'Y' for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))))
            else G[r][c].lower() for c in range(W)))
    for flags in itertools.product([True, False], [False, True], [True, False], [True, False], [True, False]):
        electric, diag, slide, yb, ob = flags
        if not electric and diag: continue
        f = crossings(make_step(*flags))
        print(f'electric={electric!s:5} diagonal={diag!s:5} slide={slide!s:5} yellow_blocks={yb!s:5} '
              f'orange_blocks_blue={ob!s:5} -> {len(f):3d} entry/exit pairs')
