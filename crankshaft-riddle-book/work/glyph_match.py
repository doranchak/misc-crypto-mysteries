# Template-match the 3-D text glyphs in the decoded image against rendered characters from several scripts.
# Observed face mask = pixels with value 14..16 inside each glyph box; candidates rendered in heavy fonts at several sizes.
import sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
img = np.load(sys.argv[1])
boxes = {
 'L1g1': (25, 41, 8, 28), 'L1g2': (25, 41, 26, 47), 'L1g3': (25, 41, 56, 78), 'L1g4': (25, 41, 76, 97),
 'L1g5': (25, 41, 108, 128), 'L1g6': (25, 41, 124, 145),
 'L2g1': (57, 79, 0, 25), 'L2g2': (57, 79, 22, 43), 'L2g3': (57, 79, 39, 66), 'L2g4': (57, 79, 63, 83),
 'L2g5': (57, 79, 79, 100), 'L2g6': (57, 79, 96, 118), 'L2g7': (57, 79, 114, 143)}
lo, hi = (14, 16)
obs = {k: ((img[r0:r1, c0:c1] >= lo) & (img[r0:r1, c0:c1] <= hi)) for k, (r0, r1, c0, c1) in boxes.items()}
cands = sys.argv[2]
fonts = [("/System/Library/Fonts/ヒラギノ角ゴシック W9.ttc", 0), ("/System/Library/Fonts/Hiragino Sans GB.ttc", 2), ("/System/Library/Fonts/STHeiti Medium.ttc", 1)]
def render(ch, f):
    im = Image.new("L", (40, 40), 0); d = ImageDraw.Draw(im)
    d.text((8, 4), ch, font=f, fill=255)
    m = np.array(im) > 110
    ys, xs = np.nonzero(m)
    if len(ys) == 0: return None
    return m[ys.min():ys.max()+1, xs.min():xs.max()+1]
def best_dice(O, M):
    H, W = O.shape; h, w = M.shape
    if h > H or w > W: return 0
    best = 0
    for y in range(H-h+1):
        for x in range(W-w+1):
            sub = O[y:y+h, x:x+w]
            inter = (sub & M).sum()
            tot = O.sum() + M.sum()
            best = max(best, 2*inter/tot)
    return best
templates = []
for fp, idx in fonts:
    for size in range(11, 19):
        f = ImageFont.truetype(fp, size, index=idx)
        for ch in cands:
            m = render(ch, f)
            if m is not None and m.sum() > 10:
                templates.append((ch, fp.split('/')[-1][:10], size, m))
out = {}
for k, O in obs.items():
    scores = {}
    for ch, fn, size, m in templates:
        s = best_dice(O, m)
        if s > scores.get(ch, (0,))[0]: scores[ch] = (s, fn, size)
    top = sorted(scores.items(), key=lambda t: -t[1][0])[:8]
    out[k] = top
    print(k, " ".join(f"{ch}:{s:.2f}" for ch, (s, fn, size) in top))
