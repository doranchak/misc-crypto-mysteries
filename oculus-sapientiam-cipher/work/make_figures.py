"""Figures for the report: the header line decoded glyph by glyph, and a side-by-side
of the image with the Latin verses. Uses results/transcription.json (from
verify_transcription.py) and the decrypt() of solve.py."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "work"))
from solve import decrypt, CT  # noqa: E402

T = json.load(open(os.path.join(ROOT, "results/transcription.json")))
im = Image.open(os.path.join(ROOT, "src/original.png")).convert("RGB")
ARIAL = "/System/Library/Fonts/Supplemental/Arial.ttf"
ARIALB = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
MONO = "/System/Library/Fonts/Menlo.ttc"


def header_decoded():
    hdr = T["lines"][0]["glyphs"]
    pt = decrypt(CT)
    key = "ARSEN"
    cell = 74
    W, H = cell * len(hdr) + 150, 300
    out = Image.new("RGB", (W, H), "black")
    d = ImageDraw.Draw(out)
    f = ImageFont.truetype(MONO, 24); fb = ImageFont.truetype(MONO, 28); fs = ImageFont.truetype(ARIAL, 17)
    labels = [("glyph", 10), ("key typed", 100), ("ARSEN", 140), ("-33", 180), ("plaintext", 225)]
    for t, y in labels:
        d.text((8, y), t, font=fs, fill=(150, 150, 150))
    li = 0
    for i, g in enumerate(hdr):
        x = 150 + i * cell
        c = im.crop((g["x0"] - 3, 50, g["x1"] + 3, 128))
        s = min(1.0, (cell - 6) / c.width)
        c = c.resize((max(1, int(c.width * s)), int(c.height * s)))
        out.paste(c, (x + (cell - c.width) // 2, 8))
        ch = g["char"]
        d.text((x + cell // 2, 112), ch, font=fb, fill=(255, 255, 255), anchor="mm")
        if ch.isalpha():
            k = key[li % 5]; li += 1
            d.text((x + cell // 2, 152), k, font=f, fill=(255, 200, 80), anchor="mm")
            d.text((x + cell // 2, 192), "-7", font=fs, fill=(150, 150, 150), anchor="mm")
            col = (90, 255, 140)
        else:
            col = (200, 200, 200)
        d.text((x + cell // 2, 238), pt[i], font=fb, fill=col, anchor="mm")
    d.text((150, 272), "shift back by the ARSEN key letter (A=0 … Z=25), then by 33 ≡ 7 (arsenic’s atomic number); non-letters pass through",
           font=fs, fill=(150, 150, 150))
    out.save(os.path.join(ROOT, "img/header_decoded.png"))


def side_by_side():
    EN = {
        1: "The eye that was seeking the key",
        2: "to understanding the unknown above",
        3: "looked downward",
        4: "so that it might find the truth.",
        5: "The secret lay hidden in the table",
        6: "of the dreamer, whose name",
        7: "agreed with copper.",
        9: "A great Roman leader",
        10: "changed the truth above",
        11: "by exactly the same number",
        12: "of steps.",
        13: "The writings",
        14: "of Bellaso distorted the truth",
        15: "",
        16: "by using my name.",
        18: "If you want",
        19: "to see the truth,",
        20: "invert",
        21: "their actions.",
    }
    W = 2100 + 1260
    out = Image.new("RGB", (W, 2100), "black")
    out.paste(im, (0, 0))
    d = ImageDraw.Draw(out)
    fl = ImageFont.truetype(ARIALB, 27); fe = ImageFont.truetype(ARIAL, 25)
    for L in T["lines"]:
        a, b = L["band"]
        y = (a + b) // 2
        if L["line"] == 0:
            d.text((2140, y - 16), L["text"], font=ImageFont.truetype(MONO, 30), fill=(120, 255, 120), anchor="lm")
            d.text((2140, y + 22), "→ " + decrypt(CT), font=ImageFont.truetype(MONO, 30), fill=(255, 220, 120), anchor="lm")
            continue
        d.text((2140, y), L["text"], font=fl, fill=(120, 255, 120), anchor="lm")
        if EN.get(L["line"]):
            d.text((2720, y), EN[L["line"]], font=fe, fill=(200, 200, 200), anchor="lm")
    d.line([(2110, 40), (2110, 2060)], fill=(60, 60, 60), width=2)
    out.save(os.path.join(ROOT, "img/side_by_side.png"))
    out.resize((W // 2, 1050), Image.LANCZOS).save(os.path.join(ROOT, "img/side_by_side_small.png"))


if __name__ == "__main__":
    header_decoded()
    side_by_side()
    print("ok")
