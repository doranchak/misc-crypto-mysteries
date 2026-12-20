"""Group labelled glyphs into hex tokens, write token list + an overlay image for checking."""
import sys, json
import numpy as np
from PIL import Image, ImageDraw
src, inj, outj, overlay = sys.argv[1:5]
meta = json.load(open(inj))
H, W = Image.open(src).size[::-1]
g = sorted(meta, key=lambda m: m["x0"])
used = [False] * len(g); toks = []
for i, c in enumerate(g):
    if used[i]: continue
    grp = [c]; used[i] = True
    for j in range(i + 1, len(g)):
        d = g[j]
        if used[j]: continue
        gap = d["x0"] - grp[-1]["x1"]
        if gap > 6: break
        yov = min(d["y1"], grp[-1]["y1"]) - max(d["y0"], grp[-1]["y0"])
        if gap >= -1 and yov > 0:
            grp.append(d); used[j] = True
    lab = "".join(m.get("label", "?") if m.get("full") else "?" for m in grp)
    x0 = min(m["x0"] for m in grp); x1 = max(m["x1"] for m in grp)
    y0 = min(m["y0"] for m in grp); y1 = max(m["y1"] for m in grp)
    toks.append({"text": lab, "x0": x0, "x1": x1, "y0": y0, "y1": y1,
                 "cx": (x0 + x1) / 2, "cy": (y0 + y1) / 2,
                 "edge": any(m["edge"] for m in grp), "n": len(grp)})
toks.sort(key=lambda t: (t["cy"], t["cx"]))
json.dump(toks, open(outj, "w"), indent=0)
print("tokens", len(toks), "complete", sum(1 for t in toks if "?" not in t["text"]))
print("partial/edge:", [t["text"] for t in toks if "?" in t["text"] or t["edge"]])
print("odd lengths:", [(t["text"], round(t["cx"]), round(t["cy"])) for t in toks if len(t["text"]) != 2])
im = Image.open(src).convert("RGB").resize((W * 2, H * 2), Image.NEAREST)
d = ImageDraw.Draw(im)
for t in toks:
    d.text((t["x0"] * 2, t["y1"] * 2 + 1), t["text"], fill=(220, 0, 0))
im.save(overlay)
