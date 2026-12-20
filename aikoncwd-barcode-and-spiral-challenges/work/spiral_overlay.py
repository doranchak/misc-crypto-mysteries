"""Draw the fitted golden spiral and the 31 message tokens on the follow-up image; export path + token data for the report."""
import sys, json, math
import numpy as np
from PIL import Image, ImageDraw
src, tokj, fitj, out_png, out_json = sys.argv[1:6]
toks = json.load(open(tokj))
for t in toks:
    if t["text"] == "A" and abs(t["cx"] - 452) < 15: t["text"] = "AA"
fit = json.load(open(fitj))
g = fit["golden_fit"]; cx, cy, la, b = g["cx"], g["cy"], g["ln_a"], g["b"]
th0, th1 = fit["theta_range"]
# path: from a bit before the first token to the centre
ths = np.linspace(th0 - 0.25, th1 + 6 * math.pi * np.sign(th1 - th0), 1400)
r = np.exp(la + b * ths)
path = [(float(cx + rr * math.cos(t)), float(cy + rr * math.sin(t))) for rr, t in zip(r, ths) if rr > 1.5]
msg = fit["tokens"]
mkey = {(round(m["cx"]), round(m["cy"])): k for k, m in enumerate(msg)}
# distance of every token to the spiral curve
P = np.array(path)
rows = []
for t in toks:
    d = float(np.hypot(P[:, 0] - t["cx"], P[:, 1] - t["cy"]).min())
    k = mkey.get((round(t["cx"]), round(t["cy"])))
    rows.append({"text": t["text"], "x0": t["x0"], "y0": t["y0"], "x1": t["x1"], "y1": t["y1"],
                 "cx": round(t["cx"], 1), "cy": round(t["cy"], 1), "edge": t["edge"],
                 "msg": k, "dist": round(d, 1)})
# tokens not used in the fit that still sit on the curve's inward continuation = NUL padding (ordered by radius, outer first)
pads = sorted([r_ for r_ in rows if r_["msg"] is None and r_["dist"] < 3], key=lambda r_: -math.hypot(r_["cx"] - cx, r_["cy"] - cy))
for k, r_ in enumerate(pads):
    r_["msg"] = len(msg) + k; r_["pad"] = True
print("padding tokens on the continuation:", [(r_["text"], r_["cx"], r_["cy"], r_["dist"]) for r_ in pads])
near_dec = sorted((r_["dist"], r_["text"], r_["cx"], r_["cy"]) for r_ in rows if r_["msg"] is None)[:8]
print("decoy tokens closest to the spiral:", near_dec)
print("message token max distance to golden curve: %.1f px" % max(r_["dist"] for r_ in rows if r_["msg"] is not None))
im = Image.open(src).convert("RGB")
ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
for r_ in rows:
    if r_["msg"] is None: d.rectangle((r_["x0"] - 2, r_["y0"] - 2, r_["x1"] + 2, r_["y1"] + 2), fill=(255, 255, 255, 170))
d.line(path, fill=(214, 120, 0, 230), width=3)
for r_ in rows:
    if r_["msg"] is not None:
        col = (40, 90, 220, 255) if r_.get("pad") else (200, 0, 60, 255)
        d.rectangle((r_["x0"] - 3, r_["y0"] - 3, r_["x1"] + 3, r_["y1"] + 3), outline=col, width=2)
im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
im.save(out_png)
json.dump({"centre": [cx, cy], "path": [[round(x, 1), round(y, 1)] for x, y in path[::4]], "tokens": rows,
           "message": fit["message"], "growth": fit["free_fit"]["quarter_turn_growth"]}, open(out_json, "w"))
