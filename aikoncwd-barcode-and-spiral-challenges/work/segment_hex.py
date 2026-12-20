"""Segment the follow-up challenge image (q0eLM1T.png) into characters and tokens."""
import sys, json
import numpy as np
from PIL import Image
from scipy import ndimage

src, out = sys.argv[1], sys.argv[2]
im = Image.open(src)
print("mode", im.mode, "size", im.size, "info", im.info)
a = np.array(im.convert("L"))
print("grey levels used:", np.unique(a)[:20], "...", len(np.unique(a)))
ink = a < 128
lab, n = ndimage.label(ink, structure=np.ones((3, 3)))
objs = ndimage.find_objects(lab)
chars = []
for i, sl in enumerate(objs):
    y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
    chars.append({"x0": x0, "x1": x1, "y0": y0, "y1": y1, "area": int((lab[sl] == i + 1).sum())})
print("components", n)
hs = sorted(c["y1"] - c["y0"] for c in chars); ws = sorted(c["x1"] - c["x0"] for c in chars)
print("height dist", np.percentile(hs, [0, 5, 50, 95, 100]), "width dist", np.percentile(ws, [0, 5, 50, 95, 100]))
# group characters into tokens: same baseline (y overlap) and horizontal gap small
chars.sort(key=lambda c: c["x0"])
used = [False] * len(chars); tokens = []
for i, c in enumerate(chars):
    if used[i]: continue
    grp = [c]; used[i] = True
    while True:
        last = grp[-1]; best = None
        for j, d in enumerate(chars):
            if used[j]: continue
            gap = d["x0"] - last["x1"]
            yov = min(d["y1"], last["y1"]) - max(d["y0"], last["y0"])
            if -1 <= gap <= 6 and yov > 0.5 * min(d["y1"] - d["y0"], last["y1"] - last["y0"]):
                best = j; break
        if best is None: break
        grp.append(chars[best]); used[best] = True
    tokens.append({"x0": min(g["x0"] for g in grp), "x1": max(g["x1"] for g in grp),
                   "y0": min(g["y0"] for g in grp), "y1": max(g["y1"] for g in grp),
                   "nchars": len(grp), "chars": grp})
print("tokens", len(tokens), "by nchars", {k: sum(1 for t in tokens if t["nchars"] == k) for k in range(1, 5)})
json.dump(tokens, open(out, "w"), indent=0)
