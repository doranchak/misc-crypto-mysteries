"""Extra checks: glyph variants (possible hidden bits) and other extraction patterns.
Usage: python3.11 -I work/extra_checks.py <report_dir>
"""
import sys, json
import numpy as np
from PIL import Image
root = sys.argv[1]
G = json.load(open(f"{root}/results/glyphs.json"))["glyphs"]
S = json.load(open(f"{root}/results/summary.json"))
gray = np.asarray(Image.open(f"{root}/src/blro6fzvhv7i1.jpeg").convert("L")).astype(float)
L = [g for g in G if g["ch"].isalpha()]
def bm(g):
    x0, y0, x1, y1 = g["box"]
    crop = (255 - gray[y0:y1, x0:x1]) / 255.0
    can = np.zeros((26, 20)); crop = crop[-24:, :16]; h, w = crop.shape
    can[24 - h:24, 2:2 + w] = crop
    return can
def sim(A, B):
    best = -1
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            Bs = np.roll(np.roll(B, dy, 0), dx, 1)
            best = max(best, (A * Bs).sum() / (np.linalg.norm(A) * np.linalg.norm(Bs) + 1e-9))
    return best
out = {}
for ch in sorted({g["ch"] for g in L}):
    gs = [g for g in L if g["ch"] == ch]
    if len(gs) < 2:
        continue
    M = np.mean([bm(g) for g in gs], axis=0)
    sims = [sim(M, bm(g)) for g in gs]
    i = int(np.argmin(sims))
    out[ch] = {"n": len(gs), "min_sim_to_mean": round(float(min(sims)), 3), "median": round(float(np.median(sims)), 3),
               "worst_at": [gs[i]["line"], gs[i]["col"]]}
worst = sorted(out.items(), key=lambda kv: kv[1]["min_sim_to_mean"])[:6]
print("lowest glyph-to-letter-mean similarities:", worst)
# other extractions
lines = [s["text"] for s in S["sentences"]]
words = " ".join(lines[1:]).replace("—", " ").split()
alpha = lambda w: "".join(c for c in w if c.isalpha())
ws = [alpha(w) for w in words if alpha(w)]
paras = S["paragraph_break_after_line"]
res = {
 "first_letters_of_sentence_lines": "".join(l[0] for l in lines[1:]),
 "last_letters_of_sentences": "".join(alpha(l)[-1] for l in lines[1:]),
 "first_letters_of_paragraphs": "GIYBNMWMT",
 "first_letters_of_words": "".join(w[0] for w in ws),
 "second_letters_of_sentences": "".join(alpha(l)[1] if len(alpha(l)) > 1 else "" for l in lines[1:18]),
}
for k, v in res.items():
    print(k, len(v), v if k != "first_letters_of_words" else v[:0] + "(%d letters, see results/extra_checks.json)" % len(v))
json.dump({"variants": out, "extractions": res}, open(f"{root}/results/extra_checks.json", "w"), indent=1)
