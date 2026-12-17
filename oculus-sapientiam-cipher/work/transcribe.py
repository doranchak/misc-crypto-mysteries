"""Transcribe the Wingdings image by template matching against the real font.

Segments every text line into glyphs (column gaps), renders all Wingdings codes
0x21-0x7E and 0xA1-0xFF at a size fitted per line, and picks the best match by
IoU on the glyph's bounding box. Writes results/transcription.json and prints a
per-glyph table so doubtful matches can be checked by eye.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = "/System/Library/Fonts/Supplemental/Wingdings.ttf"
CODES = list(range(0x21, 0x7F)) + list(range(0xA1, 0x100))

im = np.array(Image.open(os.path.join(ROOT, "src/original.png")).convert("RGB")).astype(int)
MASK = (im[..., 1] > 90) & (im[..., 0] < 150)

# text bands (y0, y1) found from the row projection; 166-632 is the eye picture
BANDS = [(57, 121), (666, 713), (720, 766), (773, 820), (826, 872), (922, 968), (975, 1021),
         (1028, 1075), (1080, 1128), (1169, 1212), (1222, 1268), (1276, 1322), (1327, 1375),
         (1423, 1469), (1475, 1522), (1529, 1576), (1584, 1628), (1634, 1681), (1737, 1782),
         (1791, 1836), (1844, 1890), (1897, 1942), (1948, 1995)]


def segments(a, b, pad=8):
    m = MASK[a - pad:b + pad]
    col = m.any(0)
    segs, x0 = [], None
    for x, v in enumerate(col):
        if v and x0 is None:
            x0 = x
        if not v and x0 is not None:
            segs.append((x0, x)); x0 = None
    out = []
    for x0, x1 in segs:
        ys = np.where(m[:, x0:x1].any(1))[0]
        out.append(dict(x0=x0, x1=x1, y0=a - pad + ys.min(), y1=a - pad + ys.max() + 1))
    return out


def crop(x0, y0, x1, y1):
    return MASK[y0:y1, x0:x1]


_cache = {}


def render(code, size):
    key = (code, size)
    if key in _cache:
        return _cache[key]
    f = ImageFont.truetype(FONT, size, encoding="symb")
    W = size * 3
    img = Image.new("L", (W, W), 0)
    d = ImageDraw.Draw(img)
    d.text((size, size // 2), chr(0xF000 + code), font=f, fill=255)
    a = np.array(img) > 127
    if not a.any():
        _cache[key] = None
        return None
    ys, xs = np.where(a)
    # baseline-relative top: text drawn at y=size//2 with ascender; keep absolute offset for vertical position
    res = dict(bm=a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], top=ys.min() - size // 2)
    _cache[key] = res
    return res


def iou_resized(g, t):
    """IoU of glyph bitmap g against template t resized to g's shape."""
    h, w = g.shape
    ti = Image.fromarray((t * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)
    tb = np.array(ti) > 127
    inter = (g & tb).sum(); uni = (g | tb).sum()
    return inter / uni if uni else 0


def score(g, t):
    """IoU after resizing, penalised when the template's natural size differs."""
    h, w = g.shape
    th, tw = t.shape
    size_pen = abs(np.log((h + 1) / (th + 1))) + abs(np.log((w + 1) / (tw + 1)))
    return iou_resized(g, t) - 0.6 * size_pen


def match_line(segs, size):
    rows = []
    for s in segs:
        g = crop(s["x0"], s["y0"], s["x1"], s["y1"])
        best = []
        for c in CODES:
            r = render(c, size)
            if r is None:
                continue
            best.append((score(g, r["bm"]), c))
        best.sort(reverse=True)
        rows.append(best[:3])
    return rows


def main():
    lines = []
    for li, (a, b) in enumerate(BANDS):
        segs = segments(a, b)
        bestsize, bestrows, bestavg = None, None, -9
        sizes = range(56, 84, 2) if li == 0 else range(38, 62, 2)
        for size in sizes:
            rows = match_line(segs, size)
            avg = np.mean([r[0][0] for r in rows])
            if avg > bestavg:
                bestsize, bestrows, bestavg = size, rows, avg
        glyphs = []
        prev = None
        for s, r in zip(segs, bestrows):
            gap = None if prev is None else s["x0"] - prev["x1"]
            glyphs.append(dict(x0=int(s["x0"]), x1=int(s["x1"]), y0=int(s["y0"]), y1=int(s["y1"]), gap=gap,
                               code=r[0][1], char=chr(r[0][1]), score=round(float(r[0][0]), 3),
                               alts=[(chr(c), round(float(v), 3)) for v, c in r[1:]]))
            prev = s
        lines.append(dict(band=[a, b], size=bestsize, glyphs=glyphs))
        txt = "".join((" " if (g["gap"] or 0) > 30 else "") + g["char"] for g in glyphs)
        print(f"line {li:2d} y={a:4d} size={bestsize} avg={bestavg:.3f}  {txt}")
        for g in glyphs:
            if g["score"] < 0.6 or (g["alts"] and g["score"] - g["alts"][0][1] < 0.05):
                print(f"      doubtful x={g['x0']:4d} w={g['x1']-g['x0']:3d} h={g['y1']-g['y0']:3d} best {g['char']!r} {g['score']} alts {g['alts']}")
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    json.dump(lines, open(os.path.join(ROOT, "results/transcription_auto.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
