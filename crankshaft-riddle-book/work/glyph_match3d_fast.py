# Faster generative 3-D glyph matcher: find best (font,size,D,sx) for a reference char on reference boxes,
# then rank a large candidate set (GB2312 level-1 hanzi + extras) on target boxes with those parameters.
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
img = np.load(sys.argv[1])
def classes(a):
    c = np.full(a.shape, 2, np.int8); c[(a >= 13) & (a <= 16)] = 0; c[a <= 8] = 1; return c
B1 = [(23, 45, 6, 28), (23, 45, 25, 50), (23, 45, 54, 78), (23, 45, 74, 99), (23, 45, 106, 128), (23, 45, 122, 147)]
fonts = [("/System/Library/Fonts/STHeiti Medium.ttc", 1), ("/System/Library/Fonts/Hiragino Sans GB.ttc", 2),
         ("/System/Library/Fonts/ヒラギノ角ゴシック W9.ttc", 0), ("/System/Library/Fonts/Supplemental/Songti.ttc", 0)]
def render(ch, f):
    im = Image.new("L", (60, 60), 0); ImageDraw.Draw(im).text((10, 6), ch, font=f, fill=255)
    m = np.array(im) > 110; ys, xs = np.nonzero(m)
    if len(ys) == 0: return None
    return m[ys.min():ys.max()+1, xs.min():xs.max()+1]
def predict(m, D, sx):
    h, w = m.shape; P = np.full((h+D+1, w+D+2), 2, np.int8)
    for k in range(D, 0, -1):
        dx = int(round(k*sx)); P[k:k+h, dx:dx+w][m] = 1
    P[:h, :w][m] = 0
    return P
def score(O, P):
    H, W = O.shape; h, w = P.shape; best = -1
    if h > H or w > W: return -1
    nb = (O != 2)
    for y in range(H-h+1):
        for x in range(W-w+1):
            full = np.full(O.shape, 2, np.int8); full[y:y+h, x:x+w] = P
            s = np.sum((full == O) & nb) / np.sum((full != 2) | nb)
            if s > best: best = s
    return best
obs = [classes(img[r0:r1, c0:c1]) for (r0, r1, c0, c1) in B1]
ref = sys.argv[2]
# 1) parameter search on reference glyphs 2,4,6
bestp = None
for fp, idx in fonts:
    for size in range(11, 22):
        f = ImageFont.truetype(fp, size, index=idx); m = render(ref, f)
        if m is None: continue
        for D in (3, 4, 5, 6):
            for sx in (0.0, 0.25, 0.5):
                P = predict(m, D, sx)
                s = np.mean([score(obs[i], P) for i in (1, 3, 5)])
                if bestp is None or s > bestp[0]: bestp = (s, fp, idx, size, D, sx)
print("best params for", ref, bestp, flush=True)
s0, fp, idx, size, D, sx = bestp
# 2) rank candidates for glyphs 1,3,5 with sizes size-1..size+1 in that font
chars = []
for hi in range(0xB0, 0xD8):
    for lo in range(0xA1, 0xFF):
        try: chars.append(bytes([hi, lo]).decode('gb2312'))
        except Exception: pass
chars += list("0123456789%&")
fs = [ImageFont.truetype(fp, z, index=idx) for z in (size-1, size, size+1)]
res = {0: [], 2: [], 4: []}
for ch in chars:
    Ps = []
    for f in fs:
        m = render(ch, f)
        if m is not None: Ps.append(predict(m, D, sx))
    for gi in res:
        res[gi].append((max(score(obs[gi], P) for P in Ps), ch))
for gi in res:
    res[gi].sort(reverse=True)
    print(f"glyph{gi+1}:", " ".join(f"{c}:{s:.2f}" for s, c in res[gi][:15]), flush=True)
