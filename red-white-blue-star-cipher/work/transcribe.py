"""Transcribe the Red, White & Blue star grid: 20x20 cells of 17x17 base pixels (image is 3x upscaled).
Groups identical star cells into pairs.  Usage: python3.11 -I transcribe.py <image.png> <grid_n>"""
import sys, json
import numpy as np
from PIL import Image

def load(path):
    a = np.array(Image.open(path).convert('RGB')).astype(int)
    return a[::3, ::3]

def cells(b, n):
    out = {}
    BG = {(0, 0, 0), (40, 35, 28)}
    for r in range(n):
        for c in range(n):
            p = b[r*17:(r+1)*17, c*17:(c+1)*17]
            key = tuple(map(tuple, p.reshape(-1, 3)))
            fg = [px for px in key if px not in BG]
            if fg:
                out[(r, c)] = p
    return out

if __name__ == '__main__':
    path, n = sys.argv[1], int(sys.argv[2])
    b = load(path)
    cs = cells(b, n)
    groups = []
    for rc, p in sorted(cs.items()):
        for g in groups:
            if np.array_equal(cs[g[0]], p):
                g.append(rc); break
        else:
            groups.append([rc])
    print('stars', len(cs), 'distinct', len(groups))
    print('group sizes', sorted(len(g) for g in groups))
    sym = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
    grid = [['.']*n for _ in range(n)]
    for i, g in enumerate(groups):
        for (r, c) in g: grid[r][c] = sym[i]
    for row in grid: print(''.join(row))
    if len(sys.argv) > 3:
        json.dump([[list(x) for x in g] for g in groups], open(sys.argv[3], 'w'))
