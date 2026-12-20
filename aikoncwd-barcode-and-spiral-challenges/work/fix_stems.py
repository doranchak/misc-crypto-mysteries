"""Split the B/8 and F/7 confusions with a stem test: B and F have a full-height left vertical stroke."""
import sys, json
import numpy as np
from PIL import Image
from collections import Counter
src, inj, outj = sys.argv[1:4]
a = np.array(Image.open(src).convert("L")) < 128
meta = json.load(open(inj))
for m in meta:
    if not m.get("full"): continue
    g = a[m["y0"]:m["y1"], m["x0"]:m["x1"]]
    stem = g[:, :2].any(axis=1).mean()          # rows with ink in two leftmost columns
    m["stem"] = round(float(stem), 2)
    if m["label"] in ("8", "B"): m["label"] = "B" if stem > 0.95 else "8"
    if m["label"] in ("F", "7"): m["label"] = "F" if g[:, :1].all(axis=1).mean() > 0.9 else "7"
json.dump(meta, open(outj, "w"))
print(Counter(m["label"] for m in meta if m.get("full")))
print("B/8 stems", sorted((m["label"], m["stem"]) for m in meta if m.get("full") and m["label"] in "8B"))
