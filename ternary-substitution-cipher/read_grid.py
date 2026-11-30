"""Read the tile grids in key.png and example.png.

Each square cell holds a "\\" stroke, a "/" stroke or nothing. A cell is
classified by sampling dark pixels along its two diagonals. The grid
origin and pitch were fitted to the checkerboard background.

Run: /opt/homebrew/bin/python3.11 read_grid.py   (prints both grids)
"""
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
# (image, x0, y0, pitch, columns, rows) - the checkerboard squares are the cells
GRIDS = {'key': ('key.png', 7.7, 7.7, 33.85, 28, 5),
         'example': ('example.png', 4.0, 5.0, 42.2, 24, 8)}
DIGIT = {'.': 0, '\\': 1, '/': 2}


def read(name):
    f, x0, y0, p, ncol, nrow = GRIDS[name]
    a = np.asarray(Image.open(os.path.join(HERE, f)).convert('RGB')).astype(int)
    dark = a.sum(2) < 250
    H, W = dark.shape

    def frac(pts):
        hits = []
        for x, y in pts:
            x, y = int(round(x)), int(round(y))
            hits.append(bool(dark[max(0, y - 2):y + 3, max(0, x - 2):x + 3].any()) if 0 <= x < W and 0 <= y < H else False)
        return float(np.mean(hits))

    rows, scores = [], []
    for r in range(nrow):
        s = ''
        for c in range(ncol):
            cx, cy = x0 + c * p, y0 + r * p
            ts = np.linspace(0.2, 0.8, 13)
            back = frac([(cx + t * p, cy + t * p) for t in ts])
            fwd = frac([(cx + t * p, cy + (1 - t) * p) for t in ts])
            if back > 0.8 and fwd < 0.5: s += '\\'
            elif fwd > 0.8 and back < 0.5: s += '/'
            elif back < 0.3 and fwd < 0.3: s += '.'
            else: s += '?'
            scores.append((r, c, back, fwd))
        rows.append(s)
    return rows, scores


def values(rows, top):
    """Column values for the three rows starting at `top`: top row = units, then threes, then nines."""
    return [DIGIT[rows[top][c]] + 3 * DIGIT[rows[top + 1][c]] + 9 * DIGIT[rows[top + 2][c]] for c in range(len(rows[top]))]


if __name__ == '__main__':
    for name in GRIDS:
        rows, _ = read(name)
        print(name)
        for i, s in enumerate(rows):
            print(f'  {i} |{s}|')
