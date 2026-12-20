# Generative template match for 3-D WordArt glyphs: face (value ~15), extrusion (~4), background (sky >= 17).
# Each candidate character is rendered, extruded down-right, and compared class-by-class with the observed glyph box.
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
img = np.load(sys.argv[1])
line = sys.argv[2]
cands = sys.argv[3]
boxes = {
 '1': [(23, 45, 6, 28), (23, 45, 25, 50), (23, 45, 54, 78), (23, 45, 74, 99), (23, 45, 106, 128), (23, 45, 122, 147)],
 '2': [(55, 84, 0, 25), (55, 84, 22, 44), (55, 84, 39, 67), (55, 84, 62, 84), (55, 84, 78, 101), (55, 84, 95, 119), (55, 84, 113, 144)]}[line]
def classes(a):
    c = np.full(a.shape, 2, np.int8)          # 2 = background
    c[(a >= 13) & (a <= 16)] = 0               # face
    c[a <= 8] = 1                              # dark
    return c
fonts = [("/System/Library/Fonts/STHeiti Medium.ttc", 1), ("/System/Library/Fonts/Hiragino Sans GB.ttc", 2),
         ("/System/Library/Fonts/ヒラギノ角ゴシック W9.ttc", 0), ("/System/Library/Fonts/Supplemental/Songti.ttc", 0)]
def render(ch, f):
    im = Image.new("L", (60, 60), 0); ImageDraw.Draw(im).text((10, 6), ch, font=f, fill=255)
    m = np.array(im) > 110
    ys, xs = np.nonzero(m)
    if len(ys) == 0: return None
    return m[ys.min():ys.max()+1, xs.min():xs.max()+1]
def predict(m, D, sx):
    h, w = m.shape
    P = np.full((h+D+1, w+D+2), 2, np.int8)
    for k in range(D, 0, -1):
        dx = int(round(k*sx))
        P[k:k+h, dx:dx+w][m] = 1
    P[:h, :w][m] = 0
    return P
results = {}
for bi, (r0, r1, c0, c1) in enumerate(boxes):
    O = classes(img[r0:r1, c0:c1])
    best = {}
    for fp, idx in fonts:
        try: fonts_sz = [ImageFont.truetype(fp, s, index=idx) for s in range(10, 24)]
        except Exception: continue
        for f in fonts_sz:
            for ch in cands:
                m = render(ch, f)
                if m is None: continue
                for D in (3, 4, 5, 6):
                    for sx in (0.0, 0.25, 0.5):
                        P = predict(m, D, sx)
                        H, W = O.shape; h, w = P.shape
                        if h > H or w > W: continue
                        for y in range(0, H-h+1):
                            for x in range(0, W-w+1):
                                full = np.full(O.shape, 2, np.int8); full[y:y+h, x:x+w] = P
                                inter = np.sum((full == O) & (O != 2))
                                union = np.sum((full != 2) | (O != 2))
                                score = inter / union
                                if score > best.get(ch, -9): best[ch] = score
    top = sorted(best.items(), key=lambda t: -t[1])[:8]
    print(f"line{line} glyph{bi+1}:", " ".join(f"{c}:{s:.2f}" for c, s in top), flush=True)
