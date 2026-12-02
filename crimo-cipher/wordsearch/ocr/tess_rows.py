"""Step 2b: row-level Tesseract read.  Each grid row is re-rendered from the
cleaned cell windows at uniform spacing and read with --psm 7; accepted only if
the number of characters equals the row width.
Output: SCRATCH/tess_rows.pkl  {(k, puzzle, r, c): char}"""
import os
import pickle
import subprocess
from concurrent.futures import ThreadPoolExecutor
import cv2
import numpy as np
from extract import SCRATCH

TESS = '/opt/homebrew/bin/tesseract'
WL = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ-'
TMP = SCRATCH + '/tessrows'
os.makedirs(TMP, exist_ok=True)
CAPPX = 40
STEP = 80


def row_image(g, r):
    s = CAPPX / g['cap_h']
    K = g['K']
    H = int(CAPPX * 2.2)
    im = np.full((H, STEP * K + 80), 255, np.uint8)
    for c in range(K):
        cl = g['cleans'][(r, c)]
        z = cv2.resize(cl, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
        # window centre = cell centre
        x0, y0, x1, y1 = g['wins'][(r, c)]
        cx, cy = g['infos'][(r, c)]['center']
        lcx, lcy = (cx - x0) * s, (cy - y0) * s
        ox = int(40 + STEP * c + STEP / 2 - lcx)
        oy = int(H / 2 - lcy)
        h, w = z.shape
        ya, yb = max(0, oy), min(H, oy + h)
        xa, xb = max(0, ox), min(im.shape[1], ox + w)
        im[ya:yb, xa:xb] = np.minimum(im[ya:yb, xa:xb], z[ya - oy:yb - oy, xa - ox:xb - ox])
    return im


def run(job):
    key, path, K = job
    out = subprocess.run([TESS, path, 'stdout', '--psm', '7', '-c',
                          'tessedit_char_whitelist=' + WL],
                         capture_output=True, text=True).stdout
    s = ''.join(ch for ch in out if ch in WL)
    return key, s


if __name__ == '__main__':
    G = pickle.load(open(SCRATCH + '/cells.pkl', 'rb'))
    jobs = []
    for g in G:
        for r in range(g['R']):
            key = (g['k'], g['puzzle'], r)
            path = '%s/%03d_%02d_%02d.png' % (TMP, *key)
            cv2.imwrite(path, row_image(g, r))
            jobs.append((key, path, g['K']))
    res = {}
    ok = 0
    raw = {}
    with ThreadPoolExecutor(16) as ex:
        for key, s in ex.map(run, jobs):
            raw[key] = s
    for g in G:
        for r in range(g['R']):
            s = raw[(g['k'], g['puzzle'], r)]
            if len(s) == g['K']:
                ok += 1
                for c in range(g['K']):
                    res[(g['k'], g['puzzle'], r, c)] = s[c]
    print('rows ok', ok, 'of', len(jobs))
    pickle.dump((res, raw), open(SCRATCH + '/tess_rows.pkl', 'wb'))
