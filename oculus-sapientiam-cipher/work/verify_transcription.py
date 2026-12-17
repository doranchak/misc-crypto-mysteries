"""Check the hand-read transcription against the image, glyph by glyph.

Each text line of the image is cut into glyphs (column gaps; tiny specks that are
just the tails of the neighbouring line are dropped). The transcription of that
line is rendered in the real Wingdings font at the size that fits best, and every
glyph is compared with its rendering (IoU after scaling the template to the cut).
For each glyph the best-scoring font character overall is also reported, so any
disagreement would show. Writes results/transcription.json and .txt.
"""
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = "/System/Library/Fonts/Supplemental/Wingdings.ttf"

# Hand-read transcription: the ASCII keys typed in the Wingdings font.
LINES = [
    ((57, 121), "orsam://kgrniyb.fr/phydm4wec"),
    ((666, 713), "Oculus qui clavem ad"),
    ((720, 766), "intelligendum ignotum superius"),
    ((773, 820), "quaerebat, deorsum aspexit ut"),
    ((826, 872), "veritatem inveniret."),
    ((922, 968), "Secretum in mensa"),
    ((975, 1021), "somniantis, cuius cognomen"),
    ((1028, 1075), "cum cuprum congruebat,"),
    ((1080, 1128), "latebat."),
    ((1169, 1212), "Magnus dux Romanus"),
    ((1222, 1268), "veritatem superiorem"),
    ((1276, 1322), "eodem prorsus numero"),
    ((1327, 1375), "vicibus mutavit."),
    ((1423, 1469), "Scripturae"),
    ((1475, 1522), "Bellazo veritatem"),
    ((1529, 1576), "distorquebant"),
    ((1584, 1628), "nomine meo"),
    ((1634, 1681), "utendo."),
    ((1737, 1782), "Si veritatem"),
    ((1791, 1836), "videre vis,"),
    ((1844, 1890), "actiones"),
    ((1897, 1942), "eorum"),
    ((1948, 1995), "inverte."),
]
STANZAS = [[0], [1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12], [13, 14, 15, 16, 17], [18, 19, 20, 21, 22]]
CODES = list(range(0x21, 0x7F)) + list(range(0xA1, 0x100))

im = np.array(Image.open(os.path.join(ROOT, "src/original.png")).convert("RGB")).astype(int)
MASK = (im[..., 1] > 90) & (im[..., 0] < 150)


def glyph_cuts(a, b):
    """Columns with ink inside the band (no padding, so neighbouring lines stay out)."""
    m = MASK[a:b]
    col = m.sum(0) > 0
    segs, x0 = [], None
    for x, v in enumerate(list(col) + [False]):
        if v and x0 is None:
            x0 = x
        if not v and x0 is not None:
            segs.append([x0, x]); x0 = None
    # merge pieces of one glyph split by a 1-3 px gap (bomb fuse, hand fingers)
    merged = []
    for s in segs:
        if merged and s[0] - merged[-1][1] <= 6 and (s[1] - s[0] < 12 or merged[-1][1] - merged[-1][0] < 12):
            merged[-1][1] = s[1]
        else:
            merged.append(s)
    out = []
    for x0, x1 in merged:
        sub = m[:, x0:x1]
        if sub.sum() < 25:          # specks: tails of the line above/below
            continue
        ys = np.where(sub.any(1))[0]
        out.append(dict(x0=x0, x1=x1, y0=a + ys.min(), y1=a + ys.max() + 1))
    return out


_cache = {}


def render(code, size):
    k = (code, size)
    if k not in _cache:
        f = ImageFont.truetype(FONT, size, encoding="symb")
        img = Image.new("L", (size * 3, size * 3), 0)
        ImageDraw.Draw(img).text((size, size // 2), chr(0xF000 + code), font=f, fill=255)
        a = np.array(img) > 127
        if a.any():
            ys, xs = np.where(a)
            _cache[k] = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        else:
            _cache[k] = None
    return _cache[k]


def iou(g, t):
    h, w = g.shape
    tb = np.array(Image.fromarray((t * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)) > 127
    u = (g | tb).sum()
    return float((g & tb).sum() / u) if u else 0.0


def iou_native(g, t):
    """IoU with the template at its own rendered size, centres aligned (keeps the aspect
    ratio, which is all that separates t/u and s/w: lozenge versus diamond)."""
    H = max(g.shape[0], t.shape[0]) + 2; W = max(g.shape[1], t.shape[1]) + 2
    A = np.zeros((H, W), bool); B = np.zeros((H, W), bool)
    oy, ox = (H - g.shape[0]) // 2, (W - g.shape[1]) // 2; A[oy:oy + g.shape[0], ox:ox + g.shape[1]] = g
    oy, ox = (H - t.shape[0]) // 2, (W - t.shape[1]) // 2; B[oy:oy + t.shape[0], ox:ox + t.shape[1]] = t
    u = (A | B).sum()
    return float((A & B).sum() / u) if u else 0.0


def size_ok(g, t, tol=0.35):
    return abs(np.log(g.shape[0] / t.shape[0])) < tol and abs(np.log(g.shape[1] / t.shape[1])) < tol


def main():
    out, report = [], []
    all_ok = True
    for li, ((a, b), text) in enumerate(LINES):
        cuts = glyph_cuts(a - 3, b + 3) if li else glyph_cuts(a, b)
        chars = [c for c in text if c != " "]
        if len(cuts) != len(chars):
            report.append(f"line {li}: {len(cuts)} glyphs in image but {len(chars)} characters in transcription")
            all_ok = False
            continue
        # fit the font size from the glyphs of this line
        best = None
        for size in range(36, 90, 1):
            sc = []
            for c, g in zip(chars, cuts):
                t = render(ord(c), size)
                sc.append(abs(np.log((g["y1"] - g["y0"]) / t.shape[0])) + abs(np.log((g["x1"] - g["x0"]) / t.shape[1])))
            m = float(np.median(sc))
            if best is None or m < best[0]:
                best = (m, size)
        size = best[1]
        glyphs, scores, disagree = [], [], []
        ci = 0
        prev = None
        for c, g in zip(chars, cuts):
            bm = MASK[g["y0"]:g["y1"], g["x0"]:g["x1"]]
            s_own = iou_native(bm, render(ord(c), size))
            # best character overall among those of plausible size
            cand = []
            for code in CODES:
                t = render(code, size)
                if t is not None and size_ok(bm, t):
                    cand.append((iou_native(bm, t), code))
            cand.sort(reverse=True)
            top = chr(cand[0][1]) if cand else "?"
            if top != c:
                disagree.append((c, top, round(s_own, 3), round(cand[0][0], 3)))
            word_gap = prev is not None and g["x0"] - prev["x1"] > 30
            glyphs.append(dict(char=c, code=f"0x{ord(c):02X}", x0=int(g["x0"]), x1=int(g["x1"]), y0=int(g["y0"]), y1=int(g["y1"]),
                               iou=round(s_own, 3), space_before=bool(word_gap)))
            scores.append(s_own)
            prev = g
        # check the word breaks agree too
        rebuilt = "".join((" " if gl["space_before"] else "") + gl["char"] for gl in glyphs)
        if rebuilt != text:
            report.append(f"line {li}: word breaks differ: image gives {rebuilt!r}")
            all_ok = False
        report.append(f"line {li:2d} size {size}  glyphs {len(cuts):2d}  min IoU {min(scores):.3f}  mean {np.mean(scores):.3f}  {text}")
        for d in disagree:
            report.append(f"        glyph read {d[0]!r} (IoU {d[2]}) but best font match is {d[1]!r} (IoU {d[3]})")
        out.append(dict(line=li, band=[a, b], text=text, font_size=size, glyphs=glyphs))
    report.append("ALL LINES CONSISTENT" if all_ok else "SOME LINES NEED ATTENTION")
    print("\n".join(report))
    json.dump(dict(lines=out, stanzas=STANZAS), open(os.path.join(ROOT, "results/transcription.json"), "w"), indent=1, ensure_ascii=False)
    with open(os.path.join(ROOT, "results/transcription.txt"), "w") as f:
        f.write("Wingdings keys typed (one image line per text line; blank line between stanzas)\n\n")
        for st in STANZAS:
            for i in st:
                f.write(LINES[i][1] + "\n")
            f.write("\n")
        f.write("Glyph check:\n" + "\n".join(report) + "\n")


if __name__ == "__main__":
    main()
