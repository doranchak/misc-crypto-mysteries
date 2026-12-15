#!/usr/bin/env python3
"""Figures + blind glyph-matching check for r/DecodeMe 9qr34k.

1. img/wingdings_chart.png : Microsoft Wingdings (macOS Supplemental/Wingdings.ttf)
   glyphs for keyboard keys 0x21-0x7E, the nine keys used in the post highlighted.
2. img/glyph_compare.png   : each distinct post glyph (Unicode, as Reddit shows it)
   next to the real Wingdings glyph of the decoded letter.
3. img/thumb_panel.png     : post text (Unicode rendering) and the decoded text.
4. results/glyph_match.txt : blind test - every post glyph, rendered from two
   ordinary Unicode fonts, is matched by pixels against all 94 Wingdings glyphs;
   the nearest glyph's key letter is read off without using any translator table.

Run with /opt/homebrew/bin/python3.11 -I make_figures.py (relative paths only).
"""
import json
import os
import unicodedata

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IMG = os.path.join(ROOT, "img")
RES = os.path.join(ROOT, "results")
SRC = os.path.join(ROOT, "src")

WING = "/System/Library/Fonts/Supplemental/Wingdings.ttf"
UFONTS = {
    "STIX Two Math": "/System/Library/Fonts/Supplemental/STIXTwoMath.otf",
    "Apple Symbols": "/System/Library/Fonts/Apple Symbols.ttf",
    "Menlo": "/System/Library/Fonts/Menlo.ttc",
}
TEXTF = "/System/Library/Fonts/Supplemental/Arial.ttf"
TEXTB = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"

post = json.load(open(os.path.join(SRC, "pullpush-post-9qr34k.json"), encoding="utf-8"))["data"][0]
CT = post["selftext"]
GLYPHS = [c for c in CT if c not in (" ", "︎")]
DISTINCT = []
for c in GLYPHS:
    if c not in DISTINCT:
        DISTINCT.append(c)
PLAIN = "lol this is easy"
EXPECT = dict(zip(GLYPHS, PLAIN.replace(" ", "")))


def has_glyph(path, ch):
    from fontTools.ttLib import TTFont, TTCollection
    f = TTCollection(path).fonts[0] if path.endswith(".ttc") else TTFont(path)
    return ord(ch) in f.getBestCmap()


def wing_font(size):
    return ImageFont.truetype(WING, size, encoding="symb")


def wing_char(key):
    return chr(0xF000 + ord(key))


def render(ch, font, size=200):
    im = Image.new("L", (size * 2, size * 2), 0)
    d = ImageDraw.Draw(im)
    d.text((size // 2, size // 2), ch, font=font, fill=255)
    return np.array(im)


def normalise(a, n=64):
    """Crop to ink bbox, keep aspect, pad to n x n, light blur, binarise -> float."""
    ys, xs = np.nonzero(a > 127)
    if len(xs) == 0:
        return None
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = a.shape
    s = (n - 4) / max(h, w)
    im = Image.fromarray(a).resize((max(1, round(w * s)), max(1, round(h * s))), Image.LANCZOS)
    can = Image.new("L", (n, n), 0)
    can.paste(im, ((n - im.width) // 2, (n - im.height) // 2))
    can = can.filter(ImageFilter.GaussianBlur(1.2))
    return np.asarray(can, dtype=float) / 255.0


def sim(a, b):
    return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum()))


def blind_match():
    wf = wing_font(160)
    keys = [chr(k) for k in range(0x21, 0x7F)]
    wvec = {k: normalise(render(wing_char(k), wf, 200)) for k in keys}
    lines = ["Blind pixel match: post glyph (Unicode font) vs all 94 Wingdings keyboard glyphs 0x21-0x7E",
             "score = cosine similarity of bbox-normalised, blurred 64x64 bitmaps", ""]
    summary = {}
    for fname, fpath in UFONTS.items():
        uf = ImageFont.truetype(fpath, 160)
        decoded, ranks = [], {}
        lines.append("== font: %s" % fname)
        for ch in DISTINCT:
            if not has_glyph(fpath, ch):
                lines.append("  U+%04X not in font, skipped" % ord(ch))
                ranks[ch] = None
                continue
            v = normalise(render(ch, uf, 200))
            sc = sorted(((sim(v, wvec[k]), k) for k in keys if wvec[k] is not None), reverse=True)
            order = [k for _, k in sc]
            r = order.index(EXPECT[ch]) + 1
            ranks[ch] = r
            lines.append("  U+%04X %-36s expected %r rank %2d; top3 %s" % (
                ord(ch), unicodedata.name(ch), EXPECT[ch], r,
                ", ".join("%r %.3f" % (k, s) for s, k in sc[:3])))
        best = "".join(
            (EXPECT[c] if ranks.get(c) == 1 else ("?" if ranks.get(c) is None else "#")) if c != " " else " "
            for c in CT.replace("︎", ""))
        lines.append("  blind top-1 reading ('#' = top-1 wrong, '?' = glyph missing): %s" % best)
        lines.append("")
        summary[fname] = ranks
    open(os.path.join(RES, "glyph_match.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return summary


def pick_ufont(ch, size):
    for p in (UFONTS["STIX Two Math"], UFONTS["Apple Symbols"]):
        if has_glyph(p, ch):
            return ImageFont.truetype(p, size)
    return ImageFont.truetype(UFONTS["STIX Two Math"], size)


def chart():
    used = set(PLAIN.replace(" ", ""))
    cols, cell = 16, 74
    keys = [chr(k) for k in range(0x20, 0x80)]
    rows = (len(keys) + cols - 1) // cols
    W, H = cols * cell + 20, rows * cell + 60
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    wf, lf = wing_font(40), ImageFont.truetype(TEXTB, 14)
    d.text((10, 10), "Microsoft Wingdings: keyboard key -> glyph (0x20-0x7F); keys used in the post highlighted",
           font=ImageFont.truetype(TEXTB, 17), fill="black")
    for i, k in enumerate(keys):
        x, y = 10 + (i % cols) * cell, 45 + (i // cols) * cell
        fill = (255, 236, 160) if k in used else (246, 246, 242)
        d.rectangle([x + 2, y + 2, x + cell - 2, y + cell - 2], fill=fill, outline=(200, 200, 190))
        lab = "sp" if k == " " else ("DEL" if k == "\x7f" else k)
        d.text((x + 6, y + 4), lab, font=lf, fill=(160, 40, 10) if k in used else (90, 90, 90))
        if k not in (" ", "\x7f"):
            d.text((x + cell // 2, y + cell // 2 + 8), wing_char(k), font=wf, fill="black", anchor="mm")
    im.save(os.path.join(IMG, "wingdings_chart.png"))


def compare():
    rowh, W = 96, 980
    im = Image.new("RGB", (W, 70 + rowh * len(DISTINCT)), "white")
    d = ImageDraw.Draw(im)
    hf, tf, mf = ImageFont.truetype(TEXTB, 16), ImageFont.truetype(TEXTF, 15), ImageFont.truetype(TEXTB, 30)
    hdr = ["post glyph (Unicode)", "code point / name", "Wingdings.ttf glyph", "key"]
    xs = [20, 190, 600, 820]
    for x, h in zip(xs, hdr):
        d.text((x, 20), h, font=hf, fill="black")
    for i, ch in enumerate(DISTINCT):
        y = 60 + i * rowh
        d.line([10, y, W - 10, y], fill=(220, 220, 210))
        d.text((80, y + rowh // 2), ch, font=pick_ufont(ch, 64), fill="black", anchor="mm")
        d.text((xs[1], y + 28), "U+%04X" % ord(ch), font=hf, fill="black")
        d.text((xs[1], y + 52), unicodedata.name(ch), font=tf, fill=(80, 80, 80))
        d.text((xs[2] + 80, y + rowh // 2), wing_char(EXPECT[ch]), font=wing_font(64), fill="black", anchor="mm")
        d.text((xs[3] + 20, y + rowh // 2), EXPECT[ch], font=mf, fill=(160, 40, 10), anchor="mm")
    im.save(os.path.join(IMG, "glyph_compare.png"))


def thumb():
    W, H = 1500, 1000
    im = Image.new("RGB", (W, H), (250, 250, 247))
    d = ImageDraw.Draw(im)
    d.text((W // 2, 110), "r/DecodeMe: “Should be pretty easy.. DO NOT USE GOOGLE”",
           font=ImageFont.truetype(TEXTB, 46), fill=(30, 30, 30), anchor="mm")
    words = CT.replace("︎", "").split(" ")
    pw = PLAIN.split(" ")
    size, step, gap = 84, 94, 64
    widths = [len(w) * step for w in words]
    total = sum(widths) + gap * (len(words) - 1)
    x = (W - total) // 2
    for w, p, wd in zip(words, pw, widths):
        for j, ch in enumerate(w):
            cx = x + j * step + step // 2
            d.text((cx, 390), ch, font=pick_ufont(ch, size), fill="black", anchor="mm")
            d.text((cx, 530), p[j], font=ImageFont.truetype(TEXTB, 66), fill=(11, 110, 79), anchor="mm")
        x += wd + gap
    d.text((W // 2, 720), "Wingdings  →  “lol this is easy”",
           font=ImageFont.truetype(TEXTB, 68), fill=(11, 110, 79), anchor="mm")
    d.text((W // 2, 840), "Unicode look-alikes from the LingoJam Wingdings Translator (u/CmoneyPlayz, Oct 2018)",
           font=ImageFont.truetype(TEXTF, 32), fill=(100, 100, 95), anchor="mm")
    im.save(os.path.join(IMG, "thumb_panel.png"))


if __name__ == "__main__":
    os.makedirs(IMG, exist_ok=True)
    os.makedirs(RES, exist_ok=True)
    blind_match()
    chart()
    compare()
    thumb()
