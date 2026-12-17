"""Cut clean glyph tiles (one per letter + punctuation) from the post image,
write the plaintext / acrostic results, and dump data for the report.

Usage: python3.11 -I work/make_assets.py <report_dir>
"""
import sys, json
from collections import Counter
import numpy as np
from PIL import Image

root = sys.argv[1]
G = json.load(open(f"{root}/results/glyphs.json"))
cc = json.load(open(f"{root}/results/cluster_check.json"))
seg = json.load(open(f"{root}/results/segments.json"))
lines = [l.rstrip("\n") for l in open(f"{root}/work/plaintext_lines.txt", encoding="utf-8") if l.strip()]
rgb = Image.open(f"{root}/src/blro6fzvhv7i1.jpeg").convert("RGB")
a = np.asarray(rgb).astype(int)
gray = a.mean(axis=2)
glyphs = G["glyphs"]

SCALE = 3
def tile(g, name):
    """Glyph cell with every pixel outside this glyph's own ink runs whitened."""
    x0, y0, x1, y1 = g["cell"]
    x0 -= 1; x1 += 1
    keep = np.zeros(gray.shape, bool)
    for b in g["runs"]:
        keep[b[1] - 1:b[3] + 1, b[0] - 1:b[2] + 1] = True
    crop = gray[y0:y1, x0:x1].copy()
    crop[~keep[y0:y1, x0:x1]] = 255
    crop = np.clip((crop - 40) * 1.25, 0, 255)          # a little more contrast
    im = Image.fromarray(crop.astype(np.uint8)).resize(((x1 - x0) * SCALE, (y1 - y0) * SCALE), Image.LANCZOS)
    im.save(f"{root}/img/t_{name}.png")
    return {"w": im.width, "h": im.height}

tiles = {}
samples = cc["samples"]
for ch, s in samples.items():
    g = next(g for g in glyphs if g["line"] == s["line"] and g["col"] == s["col"])
    tiles[ch] = tile(g, ch)
punct = {".": "dot", ",": "comma", "'": "apos", "(": "lpar", ")": "rpar", "—": "dash"}
for p, name in punct.items():
    g = next((g for g in glyphs if g["ch"] == p), None)
    if g:
        tiles[p] = dict(tile(g, name), file=name)

# sentences = lines that start with a capital after a full stop / paragraph break
# (in this letter every sentence starts on a new line; wrapped tails are continuations)
starts = [0, 1, 3, 4, 5, 6, 7, 9, 11, 12, 14, 15, 16, 17, 18, 19, 20, 21, 22, 24, 25]
sentences = []
for i, s in enumerate(starts):
    e = starts[i + 1] if i + 1 < len(starts) else len(lines)
    sentences.append({"lines": list(range(s, e)), "text": " ".join(lines[s:e])})
# paragraph breaks from the vertical gaps between text lines
ys = [L["y0"] for L in seg["lines"]]
para_after = [i for i in range(len(ys) - 1) if ys[i + 1] - ys[i] > 60]

body = sentences[1:18]          # title excluded; sign-off lines after "Even the cleverest..."
acro_body = "".join(s["text"][0] for s in body)
acro_all = "".join(s["text"][0] for s in sentences[1:])

text = "\n".join(lines)
letters = [c for c in text if c.isalpha()]
cnt = Counter(letters)

with open(f"{root}/results/plaintext.txt", "w", encoding="utf-8") as f:
    for i, l in enumerate(lines):
        f.write(l + "\n")
        if i in para_after:
            f.write("\n")
json.dump({"sentences": sentences, "paragraph_break_after_line": para_after,
           "acrostic_body": acro_body, "acrostic_all_lines": acro_all,
           "letter_counts": dict(sorted(cnt.items())), "letters_total": len(letters),
           "tiles": tiles}, open(f"{root}/results/summary.json", "w"), indent=1)
print("acrostic (body, 17 sentences):", acro_body)
print("acrostic (every sentence after the title):", acro_all)
print("letters:", len(letters), "distinct:", len(cnt), "missing:", sorted(set("ABCDEFGHIJKLMNOPQRSTUVWXYZ") - set(cnt)))
print("paragraph breaks after lines:", para_after)
