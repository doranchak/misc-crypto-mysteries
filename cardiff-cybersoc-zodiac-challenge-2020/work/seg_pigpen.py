# Segment the Challenge 1 Pigpen ciphertext image into glyphs, classify each glyph
# by its strokes (box sides present / wedge direction) and a dot, then map to letters
# using the standard Pigpen key (A-I grid, J-R dotted grid, S-V X, W-Z dotted X).
import sys, json
import numpy as np
from PIL import Image
src, outdir = sys.argv[1], sys.argv[2]
img = Image.open(src).convert('L')
im = np.array(img).astype(int)
H, W = im.shape
ink = im < 128
bands = [(49, 66), (73, 90), (97, 114), (121, 138)]
glyphs = []
for li, (y0, y1) in enumerate(bands):
    cols = ink[y0:y1, :].sum(0)
    segs = []; inb = False
    for x in range(W):
        if cols[x] > 0 and not inb: x0 = x; inb = True
        elif cols[x] == 0 and inb: segs.append((x0, x)); inb = False
    # merge segments separated by tiny gaps (<=1px) -- glyph internals
    merged = []
    for s in segs:
        if merged and s[0] - merged[-1][1] <= 1: merged[-1] = (merged[-1][0], s[1])
        else: merged.append(s)
    gaps = [merged[i+1][0] - merged[i][1] for i in range(len(merged)-1)]
    print('line', li, 'nseg', len(merged), 'widths', [b-a for a,b in merged])
    print('  gaps', gaps)
    for i,(a,b) in enumerate(merged):
        glyphs.append(dict(line=li, x0=a, x1=b, y0=y0, y1=y1, gap_before=(a - merged[i-1][1]) if i else None))
json.dump(glyphs, open(outdir + '/glyph_boxes.json', 'w'))
