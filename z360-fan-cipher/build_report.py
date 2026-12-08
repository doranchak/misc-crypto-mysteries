"""Build the Z-360 report: glyph sprite, I-vs-| figure, and index.html (template.html + embedded data).

Run from the repo root, after work/transcribe_check.py and work/solve.py:
    /opt/homebrew/bin/python3.11 z360-fan-cipher/build_report.py
"""
import json, os, string
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(HERE, *a)
solve = json.load(open(P("results", "solve.json")))
cells = json.load(open(P("results", "cells.json")))
check = json.load(open(P("results", "glyph_check.json")))
rows = [ln.split() for ln in open(P("transcription.txt")) if ln.strip() and not ln.startswith("#")]
T = [x for r in rows for x in r]
KEY = solve["key"]
centres = cells["centres"]

gray = np.array(Image.open(P("images", "z360.jpg")).convert("L")).astype(float)


def crop(i, h=20):
    # blank everything more than 15 px above/below the cell centre, so the rows above and below do not bleed in
    y, x = centres[i]
    c = gray[y - h:y + h, x - h:x + h].copy()
    c[:h - 15] = 255
    c[h + 16:] = 255
    return c


def aligned_mean(idx):
    ref = crop(idx[0], 22)
    acc = []
    for i in idx:
        c = crop(i, 22)
        best, bs = None, -1e18
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                s = -np.abs(np.roll(np.roll(c, dy, 0), dx, 1)[3:-3, 3:-3] - ref[3:-3, 3:-3]).sum()
                if s > bs:
                    bs, best = s, np.roll(np.roll(c, dy, 0), dx, 1)
        acc.append(best)
    return np.mean(acc, 0)[2:-2, 2:-2]          # 40x40


# ---- glyph sprite: one averaged glyph per class, 64x64, black ink on transparent -----------------
ROLE_ORDER = ["up", "mir", "turn", "shape", "dig"]


def role(g):
    if g == "|" or KEY[g].isdigit():
        return "dig"
    if g in "⊥Λ+":
        return "turn"
    if g in string.ascii_uppercase:
        return "up"
    if g in string.ascii_lowercase:
        return "mir"
    return "shape"


order = sorted(KEY, key=lambda g: (ROLE_ORDER.index(role(g)), KEY[g] if role(g) != "up" else g))
S = 64
sprite = Image.new("RGBA", (S * len(order), S), (0, 0, 0, 0))
for k, g in enumerate(order):
    m = aligned_mean([i for i, t in enumerate(T) if t == g])
    a = np.clip((255 - m) * 1.15, 0, 255).astype(np.uint8)
    tile = Image.fromarray(a).resize((S, S), Image.LANCZOS)
    rgba = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    rgba.putalpha(tile)
    sprite.paste(rgba, (k * S, 0))
sprite.save(P("images", "glyphs.png"), optimize=True)

# ---- I vs | comparison figure ---------------------------------------------------------------------
I_idx = [i for i, t in enumerate(T) if t == "I"]
B_idx = [i for i, t in enumerate(T) if t == "|"]


def top_aligned(idx):
    out = []
    for i in idx:
        y, x = centres[i]
        ink = gray[y - 14:y + 14, x - 14:x + 14] < 128
        ys, xs = np.nonzero(ink)
        yy, xx = ys.min() + y - 14, xs.min() + x - 14
        out.append(gray[yy - 3:yy + 25, xx - 3:xx + 25])
    return np.mean(out, 0)


mI, mB = top_aligned(I_idx), top_aligned(B_idx)
Z = 10
fig = Image.new("RGB", (3 * 28 * Z + 2 * 24, 28 * Z + 34), "white")
d = ImageDraw.Draw(fig)
try:
    from PIL import ImageFont
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 17)
except OSError:
    font = None
diff = np.clip(128 + (mB - mI) * 1.6, 0, 255)
for k, (m, cap) in enumerate(((mI, f"I  (mean of {len(I_idx)})  = base64 'I'"),
                              (mB, f"|  (mean of {len(B_idx)})  = base64 '0'"),
                              (diff, "dark: only in |   light: only in I"))):
    im = Image.fromarray(m.astype(np.uint8)).resize((28 * Z, 28 * Z), Image.NEAREST).convert("RGB")
    fig.paste(im, (k * (28 * Z + 24), 0))
    d.text((k * (28 * Z + 24) + 4, 28 * Z + 8), cap, fill=(60, 60, 60), font=font)
fig.save(P("images", "i-vs-bar.png"), optimize=True)

# ---- fill template ---------------------------------------------------------------------------------
data = {
    "T": T, "key": KEY, "order": order, "roles": {g: role(g) for g in KEY},
    "centres": centres, "b64": solve["base64"], "plain": solve["plaintext"],
}
html = open(P("template.html")).read()
assert "/*DATA*/null" in html
html = html.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
open(P("index.html"), "w").write(html)
print("sprite", len(order), "glyphs; wrote index.html", len(html), "bytes")
