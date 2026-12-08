"""Locate the 24x15 glyph grid in images/z360.jpg and check transcription.txt against the pixels.

For every cell it builds a leave-one-out template for each glyph class (mean of all other cells with that
label) and reports cells whose best-matching template is not their own label.  It also measures the two
I-shaped classes ('I' and '|') against each other.  Writes results/cells.json (cell centres for the report)
and results/glyph_check.json.

Run from the repo root:  /opt/homebrew/bin/python3.11 z360-fan-cipher/work/transcribe_check.py
"""
import json, os
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
img = Image.open(os.path.join(HERE, "images", "z360.jpg")).convert("L")
ink = np.array(img) < 128


def runs(profile):
    out, start = [], None
    for i, v in enumerate(profile):
        if v and start is None:
            start = i
        if not v and start is not None:
            out.append((start, i - 1)); start = None
    return out


grid = ink[:800]                      # the signature sits below y=800
R = runs(grid.sum(1) > 0)
C = runs(grid.sum(0) > 0)
assert len(R) == 24 and len(C) == 15, (len(R), len(C))

toks = [ln.split() for ln in open(os.path.join(HERE, "transcription.txt")) if ln.strip() and not ln.startswith("#")]
assert len(toks) == 24 and all(len(r) == 15 for r in toks)
toks = [x for r in toks for x in r]

centres, cells = [], []
for (y0, y1) in R:
    for (x0, x1) in C:
        cy, cx = (y0 + y1) // 2, (x0 + x1) // 2
        box = ink[cy - 17:cy + 17, cx - 20:cx + 20]
        ys, xs = np.nonzero(box)
        my = (ys.min() + ys.max()) // 2 + cy - 17
        mx = (xs.min() + xs.max()) // 2 + cx - 20
        centres.append((int(my), int(mx)))
        cells.append(gaussian_filter(ink[my - 20:my + 20, mx - 20:mx + 20].astype(float), 1.0))
cells = np.array(cells)


def corr(p, q):
    best = -1.0
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            q2 = np.roll(np.roll(q, dy, 0), dx, 1)
            pp, qq = p - p.mean(), q2 - q2.mean()
            best = max(best, float((pp * qq).sum() / np.sqrt((pp * pp).sum() * (qq * qq).sum())))
    return best


labels = sorted(set(toks))
mismatch = []
for i, t in enumerate(toks):
    sc = {}
    for L in labels:
        idx = [j for j, u in enumerate(toks) if u == L and j != i]
        if idx:
            sc[L] = corr(cells[i], cells[idx].mean(0))
    best = max(sc, key=sc.get)
    if t in sc and best != t:
        mismatch.append({"row": i // 15 + 1, "col": i % 15 + 1, "label": t, "best": best,
                         "own": round(sc[t], 3), "best_score": round(sc[best], 3)})

# the two I-shaped glyphs
Iset = [i for i, t in enumerate(toks) if t == "I"]
Bar = [i for i, t in enumerate(toks) if t == "|"]
isplit = []
for i in Iset + Bar:
    to_I = np.mean([corr(cells[i], cells[j]) for j in Iset if j != i])
    to_B = np.mean([corr(cells[i], cells[j]) for j in Bar if j != i])
    ys, xs = np.nonzero(ink[centres[i][0] - 14:centres[i][0] + 14, centres[i][1] - 14:centres[i][1] + 14])
    isplit.append({"row": i // 15 + 1, "col": i % 15 + 1, "label": toks[i], "pos_in_quad": i % 4,
                   "height_px": int(ys.max() - ys.min() + 1),
                   "mean_corr_to_I": round(float(to_I), 3), "mean_corr_to_bar": round(float(to_B), 3)})

singletons = [L for L in labels if toks.count(L) == 1]
os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
json.dump({"rows": R, "cols": C, "centres": centres}, open(os.path.join(HERE, "results", "cells.json"), "w"))
json.dump({"distinct_glyphs": len(labels), "counts": {L: toks.count(L) for L in labels},
           "singletons_not_checked": singletons, "template_mismatches": mismatch, "I_vs_bar": isplit},
          open(os.path.join(HERE, "results", "glyph_check.json"), "w"), ensure_ascii=False, indent=1)
print("distinct glyphs:", len(labels), " singletons:", singletons)
print("template mismatches:", mismatch)
for r in isplit:
    print(r)
