"""Merge dot-in-zero parts, cut glyph bitmaps, cluster them, and write a contact sheet per cluster."""
import sys, json
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

src, outjson, sheet = sys.argv[1], sys.argv[2], sys.argv[3]
a = np.array(Image.open(src).convert("L")).astype(float)
H, W = a.shape
ink = a < 128
lab, n = ndimage.label(ink, structure=np.ones((3, 3)))
boxes = [(sl[0].start, sl[0].stop, sl[1].start, sl[1].stop) for sl in ndimage.find_objects(lab)]
# merge boxes contained in another (dot inside zero)
keep = []
for i, b in enumerate(boxes):
    inside = any(j != i and o[0] <= b[0] and o[1] >= b[1] and o[2] <= b[2] and o[3] >= b[3] for j, o in enumerate(boxes))
    if not inside: keep.append(b)
print("glyph boxes", len(keep))
GH, GW = 15, 13
feats, meta = [], []
for (y0, y1, x0, x1) in keep:
    h, w = y1 - y0, x1 - x0
    edge = y0 == 0 or x0 == 0 or y1 == H or x1 == W
    full = h >= 12 and not edge
    g = np.zeros((GH, GW))
    # align glyph to its bottom-centre in a fixed box (glyphs share baseline height 13)
    crop = 1 - a[max(0, y1 - GH):y1, max(0, x0 - 2):x0 - 2 + GW] / 255.0
    g[GH - crop.shape[0]:, :crop.shape[1]] = crop
    feats.append(g.ravel()); meta.append({"y0": int(y0), "y1": int(y1), "x0": int(x0), "x1": int(x1), "full": bool(full), "edge": bool(edge)})
F = np.array(feats)
full_idx = [i for i, m in enumerate(meta) if m["full"]]
# greedy clustering by correlation
def corr(u, v):
    u = u - u.mean(); v = v - v.mean()
    return float((u * v).sum() / (np.sqrt((u * u).sum() * (v * v).sum()) + 1e-9))
centres, assign = [], {}
for i in full_idx:
    best, bc = None, -1
    for k, c in enumerate(centres):
        s = corr(F[i], c[0])
        if s > bc: best, bc = k, s
    if best is not None and bc > 0.80:
        assign[i] = best; centres[best][1].append(i)
    else:
        centres.append([F[i], [i]]); assign[i] = len(centres) - 1
print("clusters", len(centres), "sizes", [len(c[1]) for c in centres])
for i, m in enumerate(meta): m["cluster"] = assign.get(i, -1)
json.dump(meta, open(outjson, "w"))
# contact sheet: each row = cluster, up to 20 examples at 3x
S = 3
rows = len(centres)
img = Image.new("RGB", (60 + 22 * (GW + 4) * S // 2, rows * (GH * S + 6) + 6), "white")
d = ImageDraw.Draw(img)
for r, c in enumerate(centres):
    d.text((4, 6 + r * (GH * S + 6) + 10), str(r), fill="red")
    for k, i in enumerate(c[1][:20]):
        m = meta[i]
        g = (255 - 255 * F[i].reshape(GH, GW)).clip(0, 255).astype(np.uint8)
        gi = Image.fromarray(g).resize((GW * S, GH * S), Image.NEAREST)
        img.paste(gi, (40 + k * (GW * S + 4), 6 + r * (GH * S + 6)))
img.save(sheet)
