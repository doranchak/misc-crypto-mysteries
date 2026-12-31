#!/usr/bin/env python3
"""Measure how high each dash glyph sits above the printed ruled line it is
written on.

E is written as a raised dash (the middle bar of E) and L as a dash on the
writing line (the bottom bar of L), so the reading of lines 2 and 3 depends on
telling them apart.  The ruled lines of the planner page are grey, so they are
found separately from the purple ink: for every 40-px column strip the grey
row-profile peak inside each line's band gives the rule's y, and a straight
line is fitted through those points.  Each dash's height = rule y at the
dash's x minus the y-centroid of the dash's ink.
Output: dashes.json (used by build_report.py).
"""
import json, sys
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, '.')
from reading_data import glyphs

im = np.array(Image.open('../img/decrypt.jpg').convert('RGB')).astype(int)
R, G, B = im[..., 0], im[..., 1], im[..., 2]
INK = ((B - G) > 18) & ((R + G + B) < 560)                       # purple ink
GREY = (abs(B - G) < 14) & (abs(R - G) < 14) & ((R + G + B) < 600)  # ruled lines

# rule search bands (y ranges) for the line each cipher row sits on
RULE_BAND = {0: (155, 166), 1: (175, 196), 2: (204, 225)}
rules = {}
for li, (ya, yb) in RULE_BAND.items():
    pts = []
    for x0 in range(80, 640, 20):
        prof = GREY[ya:yb, x0:x0 + 20].sum(1)
        if prof.max() >= 8:
            pts.append((x0 + 10, ya + int(np.argmax(prof))))
    xs, ys = np.array(pts).T
    a, c = np.polyfit(xs, ys, 1)
    # one pass of outlier rejection (ink crossings)
    keep = np.abs(ys - (a * xs + c)) < 2.5
    a, c = np.polyfit(xs[keep], ys[keep], 1)
    rules[li] = (a, c)
    print(f'line {li+1}: rule y = {a:.4f} x + {c:.1f}  ({keep.sum()} of {len(pts)} points)')

lab, n = ndimage.label(INK, structure=np.ones((3, 3)))
out = []
for li, k, tok, let, (x0, y0, x1, y1) in glyphs():
    if tok not in ('_', '‾'):
        continue
    a, c = rules[li]
    sub = lab[y0:y1, x0:x1]
    ids, counts = np.unique(sub[sub > 0], return_counts=True)
    # the dash = biggest FLAT ink blob (<= 7 px tall) whose centre lies in
    # this line's writing band (strokes of the lines above/below excluded)
    best, bestn = None, 0
    for i, cnt in zip(ids, counts):
        ys, xs = np.nonzero(lab == i)
        ruley = a * xs.mean() + c
        if ys.max() - ys.min() <= 7 and ruley - 28 < ys.mean() < ruley + 4 and cnt > bestn:
            best, bestn = i, cnt
    ys, xs = np.nonzero(lab == best)
    xm = xs.mean()
    h = (a * xm + c) - ys.mean()
    out.append(dict(line=li + 1, k=k, tok=tok, letter=let, x=int(round(xm)),
                    y=round(float(ys.mean()), 1), rule=round(float(a * xm + c), 1),
                    height=round(float(h), 1), length=int(xs.max() - xs.min() + 1)))
for o in out:
    print(o)
json.dump(dict(rules={str(k + 1): [round(v[0], 5), round(v[1], 2)] for k, v in rules.items()}, dashes=out),
          open('dashes.json', 'w'), ensure_ascii=False, indent=1)
