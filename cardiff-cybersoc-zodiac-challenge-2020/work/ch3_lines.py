# Challenge 3: locate the 8x17 symbol cells and the hand-drawn blue divider lines,
# then report after which symbol of each row every blue line falls.
import sys, json
import numpy as np
from PIL import Image
from scipy import ndimage
src, out = sys.argv[1], sys.argv[2]
rgb = np.array(Image.open(src).convert('RGB')).astype(int)
R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
H, W = R.shape
blue = (B > 150) & (B - R > 60) & (B - G > 30)
dark = (R < 110) & (G < 110) & (B < 110)
# the frame: strip a margin of thick black border
# find interior: rows/cols where dark fraction is huge = border
colfrac = dark.mean(0); rowfrac = dark.mean(1)
xs = np.where(colfrac < 0.5)[0]; ys = np.where(rowfrac < 0.5)[0]
# take interior bounds well inside the frame
x_in0 = next(x for x in range(W) if colfrac[x] > 0.5 and x < W//4)
print('W,H', W, H)
inner = dark.copy()
inner[:, :25] = False; inner[:, W-25:] = False; inner[:18, :] = False; inner[H-18:, :] = False
rows = inner.sum(1)
bands = []; inb = False
for y in range(H):
    if rows[y] > 2 and not inb: y0 = y; inb = True
    elif rows[y] <= 2 and inb:
        if y - y0 > 8: bands.append((y0, y))
        inb = False
print('row bands', bands, len(bands))
result = []
for ri, (y0, y1) in enumerate(bands):
    cols = inner[y0:y1].sum(0)
    segs = []; inb = False
    for x in range(W):
        if cols[x] > 0 and not inb: x0 = x; inb = True
        elif cols[x] == 0 and inb: segs.append((x0, x)); inb = False
    merged = []
    for s in segs:
        if merged and s[0] - merged[-1][1] <= 3 and (s[1] - merged[-1][0]) < 26: merged[-1] = (merged[-1][0], s[1])
        else: merged.append(s)
    centers = [(a + b) / 2 for a, b in merged]
    # blue columns within this band (require the line to cover >= 40% of band height)
    bcols = blue[y0:y1].sum(0)
    bx = [x for x in range(W) if bcols[x] >= 0.4 * (y1 - y0)]
    groups = []
    for x in bx:
        if groups and x - groups[-1][-1] <= 2: groups[-1].append(x)
        else: groups.append([x])
    lines = [float(np.mean(g)) for g in groups]
    after = [int(sum(1 for c in centers if c < lx)) for lx in lines]
    print('row', ri + 1, 'nsym', len(merged), 'blue x', [round(l) for l in lines], 'after symbol #', after)
    result.append(dict(row=ri + 1, y0=y0, y1=y1, symbols=[list(m) for m in merged], blue_x=lines, after=after))
json.dump(result, open(out, 'w'), indent=1)
