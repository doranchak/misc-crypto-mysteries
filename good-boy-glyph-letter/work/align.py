"""Align the image with the plaintext reading using the font's fixed pitch
(the letter is set in a monospaced font: every character, space and
punctuation mark takes one cell), cut every glyph, compare glyph images with
each other (no reading used), and check that every visual glyph class maps to
exactly one letter.

Usage: python3.11 -I work/align.py <report_dir>
Writes results/glyphs.json and results/cluster_check.json (incl. the representative glyph per letter).
"""
import sys, json, os
from collections import defaultdict, Counter
import numpy as np
from PIL import Image

root = sys.argv[1]
seg = json.load(open(f"{root}/results/segments.json"))
lines = [l.rstrip("\n") for l in open(f"{root}/work/plaintext_lines.txt", encoding="utf-8")]
lines = [l for l in lines if l]
rgb = Image.open(f"{root}/src/blro6fzvhv7i1.jpeg").convert("RGB")
a = np.asarray(rgb).astype(int)
gray = a.mean(axis=2)
assert len(lines) == len(seg["lines"])

X0 = min(L["boxes"][0][0] for L in seg["lines"])

def fit_line(L):
    """Per-line fit of left edge a and pitch p from full-width glyph runs
    (runs >= 10 px wide are whole glyphs and start at their cell's left edge)."""
    a, p = 74.0, 17.2
    for _ in range(4):
        ks, xs = [], []
        for b in L["boxes"]:
            if b[2] - b[0] >= 10:
                ks.append(round((b[0] - a) / p)); xs.append(b[0])
        A = np.vstack([np.ones(len(ks)), ks]).T
        (a, p), *_ = np.linalg.lstsq(A, np.array(xs, float), rcond=None)
    return float(a), float(p)

def runs_to_cells(L, a, p):
    cells = defaultdict(list)
    for b in L["boxes"]:
        cx = (b[0] + b[2]) / 2
        k = int(np.floor((cx - a + 1) / p))
        cells[k].append(b)
    return cells

fits = [fit_line(L) for L in seg["lines"]]
P = float(np.median([f[1] for f in fits]))
bad = 0
glyphs = []
for li, (txt, L) in enumerate(zip(lines, seg["lines"])):
    a, p = fits[li]
    cells = runs_to_cells(L, a, p)
    want = {k for k, c in enumerate(txt) if c != " "}
    for k in set(cells) ^ want:
        bad += 1
        print("ink/reading disagree: line", li, "col", k, repr(txt[k]) if k < len(txt) else "past end")
    wi = 0
    for k, c in enumerate(txt):
        if c == " ":
            wi += 1
            continue
        bs = cells.get(k)
        if not bs:
            continue
        box = [min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)]
        cx = int(round(a + k * p)) - 2
        glyphs.append({"line": li, "col": k, "ch": c, "word": wi,
                       "cell": [cx, L["y1"] - 22, cx + 17, L["y1"] + 2], "box": box,
                       "runs": bs})
best = (bad, P)
print("median pitch %.3f px (per-line fits %.3f-%.3f), cells where ink and reading disagree: %d"
      % (P, min(f[1] for f in fits), max(f[1] for f in fits), bad))

letters = [g for g in glyphs if g["ch"].isalpha()]
chs = np.array([g["ch"] for g in letters])

# glyph bitmaps: ink box, padded into a fixed 18x24 canvas anchored bottom-left
def bm(g):
    x0, y0, x1, y1 = g["box"]
    crop = (255 - gray[y0:y1, x0:x1]) / 255.0
    can = np.zeros((26, 20))
    crop = crop[-24:, :16]
    h, w = crop.shape
    can[26 - h - 2:26 - 2, 2:2 + w] = crop
    return can
B = [bm(g) for g in letters]

def sim(A, Bm):
    best = -1
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            Bs = np.roll(np.roll(Bm, dy, 0), dx, 1)
            v = (A * Bs).sum() / (np.linalg.norm(A) * np.linalg.norm(Bs) + 1e-9)
            best = max(best, v)
    return best

n = len(letters)
F = np.array([b.ravel() for b in B])
F = F / (np.linalg.norm(F, axis=1, keepdims=True) + 1e-9)
S0 = F @ F.T
# refine with shift tolerance for pairs that matter (top candidates)
S = S0.copy()
for i in range(n):
    cand = np.argsort(-S0[i])[:60]
    for j in cand:
        if j > i:
            v = sim(B[i], B[j]); S[i, j] = S[j, i] = max(S0[i, j], v)

th = 0.80
lab = -np.ones(n, int); k = 0
for i in range(n):
    if lab[i] >= 0: continue
    stack = [i]; lab[i] = k
    while stack:
        j = stack.pop()
        for m in np.where((S[j] > th) & (lab < 0))[0]:
            lab[m] = k; stack.append(m)
    k += 1
cl = defaultdict(Counter)
for c, l in zip(chs, lab):
    cl[int(l)][str(c)] += 1
mixed = {c: dict(v) for c, v in cl.items() if len(v) > 1}
by_letter = defaultdict(set)
for c, v in cl.items():
    for ch in v: by_letter[ch].add(c)
split = {ch: [dict(cl[c]) for c in sorted(cs)] for ch, cs in by_letter.items() if len(cs) > 1}
print("letter glyphs:", n, " single-link clusters at sim>%.2f: %d" % (th, k))
print("clusters holding >1 letter:", mixed)
print("letters spread over >1 cluster:", split)

S2 = S.copy(); np.fill_diagonal(S2, -1)
nn = S2.argmax(axis=1)
nn_bad = [(letters[i]["line"], letters[i]["col"], str(chs[i]), str(chs[nn[i]]), round(float(S2[i, nn[i]]), 3))
          for i in range(n) if chs[nn[i]] != chs[i]]
print("glyphs whose most similar other glyph carries a different letter:", nn_bad)

sep = {}
for ch in sorted(set(chs)):
    idx = np.where(chs == ch)[0]; oth = np.where(chs != ch)[0]
    so = S[np.ix_(idx, oth)]
    jj = oth[np.argmax(so.max(axis=0))]
    med = float(np.median(S[np.ix_(idx, idx)][~np.eye(len(idx), dtype=bool)])) if len(idx) > 1 else 1.0
    sep[str(ch)] = {"n": int(len(idx)), "median_within": round(med, 3),
                    "max_other": round(float(so.max()), 3), "closest_other": str(chs[jj])}
for ch, v in sep.items():
    print("  ", ch, v)

os.makedirs(f"{root}/img", exist_ok=True)
samples = {}
for ch in sorted(set(chs)):
    idx = np.where(chs == ch)[0]
    i = idx[np.argmax(S[np.ix_(idx, idx)].sum(axis=1))]
    g = letters[i]
    x0, y0, x1, y1 = g["cell"]
    samples[str(ch)] = {"line": g["line"], "col": g["col"]}

counts = Counter(str(c) for c in chs)
json.dump({"pitch": P, "x0": X0, "line_fits": fits, "glyphs": glyphs}, open(f"{root}/results/glyphs.json", "w"))
json.dump({"pitch": P, "cells_disagreeing": best[0], "threshold": th, "clusters": k, "mixed": mixed,
           "split": split, "separation": sep, "nn_bad": nn_bad, "counts": dict(counts), "samples": samples},
          open(f"{root}/results/cluster_check.json", "w"), indent=1)

# reading-free check 2: average-link agglomerative clustering into k clusters
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import squareform
D = 1 - S
np.fill_diagonal(D, 0)
D = (D + D.T) / 2
Z = linkage(squareform(D, checks=False), method="average")
agg = {}
for kk in (23, 24, 25, 26, 27, 30):
    labs = fcluster(Z, kk, criterion="maxclust")
    c2 = defaultdict(Counter)
    for c, l in zip(chs, labs):
        c2[int(l)][str(c)] += 1
    impure = {l: dict(v) for l, v in c2.items() if len(v) > 1}
    lett_split = {}
    for ch in set(chs):
        ls = sorted({int(l) for c, l in zip(chs, labs) if c == ch})
        if len(ls) > 1:
            lett_split[str(ch)] = len(ls)
    agg[kk] = {"impure": impure, "letters_split": lett_split}
    print("average-link, %d clusters: impure %s, letters split %s" % (kk, impure, lett_split))
cc = json.load(open(f"{root}/results/cluster_check.json"))
cc["average_link"] = agg
json.dump(cc, open(f"{root}/results/cluster_check.json", "w"), indent=1)
