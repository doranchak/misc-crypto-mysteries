#!/usr/bin/env python3
"""Measure each glyph's box in the published key image (Toronto Star, 2014;
copy at https://ciphermysteries.com/wp-content/uploads/sites/6/2014/04/weldon-cipher-key.png)
and write work/key_glyph_boxes.json, used by segment.py for letter widths.
Usage: measure_key.py weldon-cipher-key.png"""
import json, os, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
img = cv2.imread(sys.argv[1])
g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
ink = ((g < 110) & (hsv[..., 1] < 80)).astype(np.uint8)      # black glyphs, not the red letters
ROWS = [(123, 246, 'ABCDEFGHIJKLM', [215, 350, 480, 620, 755, 870, 995, 1135, 1255, 1365, 1480, 1610, 1760]),
        (428, 541, 'NOPQRSTUVWXYZ', None), (705, 818, 'abcdefghijklm', None), (966, 1074, 'nopqrstuvwxyz', None)]

def segments(col, mg):
    segs, start, gap = [], None, 0
    for x, v in enumerate(col > 0):
        if v:
            if start is None:
                start = x
            gap = 0; end = x
        elif start is not None:
            gap += 1
            if gap >= mg:
                segs.append([start, end]); start = None
    if start is not None:
        segs.append([start, end])
    return [s for s in segs if s[1] - s[0] >= 2]

out = {}
for y0, y1, letters, centers in ROWS:
    band = ink[y0:y1]; col = band.sum(0)
    if centers is None:       # rows with clean gaps: take centres from a 13-way split
        mg = [m for m in range(3, 40) if len([s for s in segments(col, m) if s[1] - s[0] > 4]) == 13][0]
        centers = [(a + b) / 2 for a, b in [s for s in segments(col, mg) if s[1] - s[0] > 4]]
    groups = {ch: [] for ch in letters}
    for a, b in segments(col, 2):
        k = int(np.argmin([abs((a + b) / 2 - x) for x in centers])); groups[letters[k]].append((a, b))
    for ch in letters:
        a = min(s[0] for s in groups[ch]); b = max(s[1] for s in groups[ch])
        r = np.where(band[:, a:b + 1].sum(1) > 0)[0]
        out[ch] = [int(a), int(y0 + r[0]), int(b - a + 1), int(r[-1] - r[0] + 1)]
json.dump(out, open(os.path.join(HERE, 'key_glyph_boxes.json'), 'w'))
print(len(out), 'glyphs measured')
