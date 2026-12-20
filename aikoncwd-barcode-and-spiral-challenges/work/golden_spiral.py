"""Build the 4 Fibonacci (golden) spirals of the 950x587 golden rectangle and list hex tokens lying on each."""
import sys, json, math
import numpy as np
from PIL import Image, ImageDraw

src, tokj, outj, outimg = sys.argv[1:5]
W, H = Image.open(src).size
toks = json.load(open(tokj))
# manual fix: the touching pair "AA" at (452,332) is one connected component
for t in toks:
    if t["text"] == "A" and abs(t["cx"] - 452) < 15 and abs(t["cy"] - 332) < 10: t["text"] = "AA"

def spiral(corner, steps=14, n_arc=60):
    x0, y0, x1, y1 = 0.0, 0.0, float(W), float(H)
    P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)][corner]
    pts, arcs = [], []
    for i in range(steps):
        w, h = x1 - x0, y1 - y0
        s = min(w, h)
        px, py = P
        if w >= h:   # cut a square from the end (left/right) containing P
            if abs(px - x0) < 1e-6: sq = (x0, y0, x0 + s, y1); x0 = x0 + s; cut_x = sq[2]
            else: sq = (x1 - s, y0, x1, y1); x1 = x1 - s; cut_x = sq[0]
            Q = (cut_x, y1 if abs(py - y0) < 1e-6 else y0)          # diagonal-opposite corner
            C = (cut_x, py)                                          # other corner on the cut line
        else:
            if abs(py - y0) < 1e-6: sq = (x0, y0, x1, y0 + s); y0 = y0 + s; cut_y = sq[3]
            else: sq = (x0, y1 - s, x1, y1); y1 = y1 - s; cut_y = sq[1]
            Q = (x1 if abs(px - x0) < 1e-6 else x0, cut_y)
            C = (px, cut_y)
        a0 = math.atan2(py - C[1], px - C[0]); a1 = math.atan2(Q[1] - C[1], Q[0] - C[0])
        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        for k in range(n_arc + 1):
            a = a0 + da * k / n_arc
            pts.append((C[0] + s * math.cos(a), C[1] + s * math.sin(a)))
        arcs.append({"square": sq, "centre": C, "from": P, "to": Q, "r": s})
        P = Q
    return np.array(pts), arcs

res = {}
img = Image.open(src).convert("RGB"); d = ImageDraw.Draw(img)
colours = [(230, 0, 0), (0, 150, 0), (0, 0, 230), (200, 120, 0)]
cent = np.array([[t["cx"], t["cy"]] for t in toks])
for corner in range(4):
    pts, arcs = spiral(corner)
    # arc-length parameter
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    dmat = np.hypot(cent[:, None, 0] - pts[None, :, 0], cent[:, None, 1] - pts[None, :, 1])
    j = dmat.argmin(axis=1); dist = dmat.min(axis=1)
    on = [(seg[j[i]], toks[i]["text"], round(float(dist[i]), 1)) for i in range(len(toks)) if dist[i] < 12]
    on.sort()
    hist = np.histogram(dist, bins=[0, 4, 8, 12, 16, 20, 30, 40])[0]
    res[corner] = {"on": on, "hist": hist.tolist()}
    print("corner", corner, "tokens within 4/8/12/16/20/30/40 px:", hist.tolist())
    print("   sequence:", " ".join(t for _, t, _ in on))
    d.line([tuple(p) for p in pts], fill=colours[corner], width=2)
img.save(outimg)
json.dump(res, open(outj, "w"), indent=0)
