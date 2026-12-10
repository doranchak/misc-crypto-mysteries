"""Cut every letter form out of the creator's April-2023 alphabet chart
("Old Andean Script" PDF, pages 2-6) and trace it to an SVG path.

Input : pdftoppm -r 300 -png <alphabet.pdf> <pages>/p      (p-2.png ... p-6.png)
Output: glyphs.js   window.GLYPHS = {name: {d, w, h, bar, top, bot}}  (units = 600-dpi px:
        the chart is rendered at 300 dpi and traced at 2x)

name = <LETTER>_<form>[n], form in isolated|initial|medial|final; medial
variants are numbered when the chart shows more than one (A_medial1..3 etc.).
bar = x of the word bar inside the glyph; top/bot = where the bar enters/leaves.
"""
import json, sys
import numpy as np
import cv2

PAGES_DIR = sys.argv[1]
OUT = sys.argv[2]

# column x-edges and row y-edges of each chart table (found by scanning for the grid lines)
PAGES = {
    2: ('AEIOU',  [625, 947, 1272, 1594, 1919, 2241], [525, 766, 1006, 1709, 1950]),
    3: ('BCDFG',  [625, 947, 1272, 1594, 1919, 2241], [469, 709, 950, 1422, 1663]),
    4: ('HJKLMN', [300, 625, 947, 1272, 1594, 1919, 2241], [413, 653, 894, 1597, 1838]),
    5: ('PQRSTV', [300, 625, 947, 1272, 1594, 1919, 2241], [413, 653, 894, 1366, 1606]),
    6: ('WXYZ',   [300, 613, 947, 1278, 1594], [413, 653, 894, 1134, 1375]),
}
FORMS = ['isolated', 'initial', 'medial', 'final']
UP = 2          # trace at 2x for smoother outlines
THRESH = 200    # ink = gray < THRESH (keeps the hair-thin stroke tails)


def split_medial(ink):
    rows = ink.any(1)
    segs, s = [], None
    for y, v in enumerate(rows):
        if v and s is None:
            s = y
        if not v and s is not None:
            segs.append([s, y]); s = None
    if s is not None:
        segs.append([s, len(rows)])
    merged = []
    for sg in segs:
        if merged and sg[0] - merged[-1][1] < 30:
            merged[-1][1] = sg[1]
        else:
            merged.append(sg)
    return [m for m in merged if m[1] - m[0] > 15]


def trace(gray):
    """gray crop -> SVG path d (coordinates in 2x crop px)."""
    big = cv2.resize(gray, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC)
    big = cv2.GaussianBlur(big, (3, 3), 0)
    mask = (big < THRESH).astype(np.uint8) * 255
    cnts, hier = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    parts = []
    for c in cnts:
        if cv2.contourArea(c) < 6 and len(c) < 8:
            continue
        c = cv2.approxPolyDP(c, 1.0, True)
        pts = c.reshape(-1, 2)
        if len(pts) < 3:
            continue
        parts.append('M' + ' '.join(f'{x} {y}' for x, y in pts) + 'Z')
    return ''.join(parts)


def bar_x(ink, form):
    """x of the vertical word bar: the column with the longest vertical ink run."""
    h, w = ink.shape
    thick = cv2.dilate(ink.astype(np.uint8), np.ones((1, 3), np.uint8)) > 0
    best, bx = -1, w // 2
    for x in range(w):
        col = thick[:, x]
        run = m = 0
        for v in col:
            run = run + 1 if v else 0
            m = max(m, run)
        if m > best:
            best, bx = m, x
    col = thick[:, max(0, bx - 2):bx + 3].any(1)
    ys = np.where(col)[0]
    return int(bx), int(ys.min()), int(ys.max())


def main():
    out = {}
    for p, (letters, cols, rows) in PAGES.items():
        a = cv2.imread(f'{PAGES_DIR}/p-{p}.png', cv2.IMREAD_GRAYSCALE)
        for li, L in enumerate(letters):
            x0, x1 = cols[li] + 10, cols[li + 1] - 4
            for fi, F in enumerate(FORMS):
                y0, y1 = rows[fi] + 10, rows[fi + 1] - 4
                cell = a[y0:y1, x0:x1]
                ink = cell < THRESH
                if F == 'medial':
                    parts = split_medial(ink)
                else:
                    ys = np.where(ink.any(1))[0]
                    parts = [[ys.min(), ys.max() + 1]]
                for vi, (sy, ey) in enumerate(parts):
                    xs = np.where(ink[sy:ey].any(0))[0]
                    bx0, bx1 = xs.min(), xs.max() + 1
                    pad = 3
                    gy0, gy1 = max(0, sy - pad), min(cell.shape[0], ey + pad)
                    gx0, gx1 = max(0, bx0 - pad), min(cell.shape[1], bx1 + pad)
                    crop = cell[gy0:gy1, gx0:gx1]
                    name = f'{L}_{F}' + (f'{vi + 1}' if F == 'medial' and len(parts) > 1 else '')
                    bx, top, bot = bar_x(crop < THRESH, F)
                    out[name] = dict(d=trace(crop), w=int(crop.shape[1]) * UP, h=int(crop.shape[0]) * UP,
                                     bar=bx * UP, top=top * UP, bot=bot * UP)
    with open(OUT, 'w') as f:
        f.write('// Letter forms traced from the creator\'s April-2023 "Old Andean Script" alphabet chart\n')
        f.write('// (work/build_glyphs.py). Units: 600-dpi px. bar = x of the word bar; top/bot = its extent.\n')
        f.write('window.GLYPHS=' + json.dumps(out, separators=(',', ':')) + ';\n')
    print(len(out), 'glyphs,', sum(len(v['d']) for v in out.values()) // 1024, 'KB of path data')


if __name__ == '__main__':
    main()
