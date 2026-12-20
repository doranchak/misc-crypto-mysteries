import json, math, sys
import numpy as np
toks = json.load(open(sys.argv[1]))
for t in toks:
    if t["text"] == "A" and abs(t["cx"] - 452) < 15: t["text"] = "AA"
W, H = 950, 587
# pole of each spiral by iterating subdivision
def pole(corner):
    x0, y0, x1, y1 = 0.0, 0.0, float(W), float(H)
    P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)][corner]
    for i in range(60):
        w, h = x1 - x0, y1 - y0; s = min(w, h); px, py = P
        if w >= h:
            if abs(px - x0) < 1e-9: x0 += s; cx = x0
            else: x1 -= s; cx = x1
            P = (cx, y1 if abs(py - y0) < 1e-9 else y0)
        else:
            if abs(py - y0) < 1e-9: y0 += s; cy = y0
            else: y1 -= s; cy = y1
            P = (x1 if abs(px - x0) < 1e-9 else x0, cy)
    return ((x0 + x1) / 2, (y0 + y1) / 2)
for c in range(4): print("pole", c, [round(v, 1) for v in pole(c)])
zero = [t for t in toks if t["text"] == "0"][0]
centres = {"pole3": pole(3), "lone0": (zero["cx"], zero["cy"]), "imgcentre": (W / 2, H / 2)}
GA = math.degrees(math.pi * (3 - math.sqrt(5)))
for name, (cx, cy) in centres.items():
    pts = sorted(((math.hypot(t["cx"] - cx, t["cy"] - cy), math.degrees(math.atan2(t["cy"] - cy, t["cx"] - cx)), t["text"]) for t in toks))
    print(name, (round(cx), round(cy)))
    print("  nearest 25 by radius:", " ".join(p[2] for p in pts[:25]))
    print("  radii:", [round(p[0]) for p in pts[:25]])
    diffs = [((pts[i + 1][1] - pts[i][1]) % 360) for i in range(20)]
    print("  successive angle diffs:", [round(x) for x in diffs], "golden angle", round(GA, 1))
