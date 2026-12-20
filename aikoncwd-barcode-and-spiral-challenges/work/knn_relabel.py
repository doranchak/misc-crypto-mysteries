"""Relabel glyphs by k-NN (shift-tolerant distance) seeded with tesseract labels; iterate to a fixed point."""
import sys, json
import numpy as np
from PIL import Image, ImageDraw
from collections import Counter

src, inj, outj, sheet = sys.argv[1:5]
a = np.pad(1 - np.array(Image.open(src).convert("L")).astype(float) / 255, 20)
meta = json.load(open(inj))
idx = [i for i, m in enumerate(meta) if m["full"]]
P = 2
def patch(m):
    # fixed window anchored at glyph bottom-left (all full glyphs are 13-14 px tall, ~9-11 wide)
    y1, x0 = m["y1"] + 20, m["x0"] + 20
    return a[y1 - 14 - P:y1 + P, x0 - P:x0 + 11 + P]
pat = {i: patch(meta[i]) for i in idx}
core = {i: pat[i][P:-P, P:-P] for i in idx}
def dist(i, j):
    best = 1e9
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            w = pat[j][P + dy:P + dy + 14, P + dx:P + dx + 11]
            best = min(best, float(((core[i] - w) ** 2).sum()))
    return best
n = len(idx)
D = np.zeros((n, n))
for x in range(n):
    for y in range(x + 1, n):
        D[x, y] = D[y, x] = min(dist(idx[x], idx[y]), dist(idx[y], idx[x]))
lab = [meta[i]["ocr"] for i in idx]
for it in range(10):
    new = []
    for x in range(n):
        order = [y for y in np.argsort(D[x]) if y != x and lab[y] != "?"][:5]
        votes = Counter(lab[y] for y in order)
        # weight nearest neighbour strongly
        votes[lab[order[0]]] += 1.5
        new.append(votes.most_common(1)[0][0])
    changed = sum(1 for p, q in zip(lab, new) if p != q)
    lab = new
    print("iter", it, "changed", changed)
    if not changed: break
for x, i in enumerate(idx):
    meta[i]["label"] = lab[x]
    nn = [y for y in np.argsort(D[x]) if y != x][:1][0]
    meta[i]["nn_dist"] = float(D[x, nn])
json.dump(meta, open(outj, "w"))
print(Counter(lab))
# sheet grouped by label
S = 3; cols = 40; cw, ch = 11 * S + 4, 14 * S + 4
im = Image.open(src).convert("L")
labels = sorted(set(lab))
rows = sum((lab.count(l) + cols - 1) // cols for l in labels)
img = Image.new("RGB", (30 + cols * cw, rows * ch + 10), "white"); d = ImageDraw.Draw(img)
r = 0
for l in labels:
    for k, i in enumerate([i for x, i in enumerate(idx) if lab[x] == l]):
        if k % cols == 0:
            d.text((5, r * ch + 15), l, fill="red"); r += 1
        m = meta[i]
        c = im.crop((m["x0"], m["y1"] - 14, m["x0"] + 11, m["y1"])).resize((11 * S, 14 * S), Image.NEAREST)
        img.paste(c, (30 + (k % cols) * cw, (r - 1) * ch + 5))
img.save(sheet)
