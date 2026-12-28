"""Check the transcription against the 3 images: cut each image into its letter grid and verify
that nearest-centroid glyph classification (leave-one-out) agrees with the transcribed letter everywhere."""
import sys, os, json
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(HERE, '..', 'results', 'transcription.json')))
IMG = {'1': 'luq5jbjy1rwd1.png', '2': 'yru7nbjy1rwd1.png', '3': '2ql23cjy1rwd1.png'}
def bands(proj, n):
    on = proj > 0
    segs = []; i = 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j]: j += 1
            segs.append((i, j)); i = j
        else: i += 1
    return segs
report = {}
for key, fn in IMG.items():
    im = np.array(Image.open(os.path.join(HERE, '..', 'src', fn)).convert('L')).astype(float)
    ink = (im < 128).astype(np.uint8)
    rows = T[key]; R, C = len(rows), len(rows[0])
    rs = bands(ink.sum(1), R)
    # merge row bands closer than 3 px (descenders/dots)
    merged = []
    for s in rs:
        if merged and s[0] - merged[-1][1] < 4: merged[-1] = (merged[-1][0], s[1])
        else: merged.append(s)
    rs = merged
    cs_all = bands(ink.sum(0), C)
    # columns: use regular pitch from leftmost to rightmost ink
    x0, x1 = cs_all[0][0], cs_all[-1][1]
    pitch = (x1 - x0) / C
    crops = []; labels = []
    for r, (y0, y1) in enumerate(rs[:R]):
        for c in range(C):
            xa = int(round(x0 + c * pitch)); xb = int(round(x0 + (c + 1) * pitch))
            cell = ink[rs[r][0] - 4: rs[r][1] + 4, xa:xb]
            ys, xs = np.nonzero(cell)
            crop = np.zeros((40, 30))
            if len(ys):
                sub = cell[max(0, ys.min()):ys.max() + 1, xs.min():xs.max() + 1]
                h, w = sub.shape
                yoff = ys.min()  # keep vertical position (ascender/descender info)
                crop[yoff:yoff + h, :w][:40 - yoff, :30] = sub[:40 - yoff, :30]
            crops.append(crop.ravel()); labels.append(rows[r][c])
    X = np.array(crops); L = np.array(labels)
    letters = sorted(set(L))
    sums = {l: X[L == l].sum(0) for l in letters}; cnt = {l: (L == l).sum() for l in letters}
    wrong = []
    for i in range(len(X)):
        best = None
        for l in letters:
            n = cnt[l] - (L[i] == l)
            if n == 0: continue
            mu = (sums[l] - (X[i] if L[i] == l else 0)) / n
            d = ((X[i] - mu) ** 2).sum()
            if best is None or d < best[0]: best = (d, l)
        if best[1] != L[i]: wrong.append((i // C + 1, i % C + 1, L[i], best[1]))
    print(key, 'rows found', len(rs), 'expected', R, 'cells', len(X), 'disagreements', wrong)
    report[key] = {'rows_found': len(rs), 'cells': len(X), 'disagreements': wrong}
json.dump(report, open(os.path.join(HERE, '..', 'results', 'image_check.json'), 'w'), indent=1)
