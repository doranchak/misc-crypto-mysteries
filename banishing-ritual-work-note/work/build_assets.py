# Check the transcription against the key and cut the images used by index.html.
# Run from anywhere:  /opt/homebrew/bin/python3.11 -I work/build_assets.py <report-folder>
import sys, os, json, collections
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

root = os.path.abspath(sys.argv[1])
sys.path.insert(0, os.path.join(root, "work"))
from glyph_data import KEY, LINES, READING

photo = Image.open(os.path.join(root, "src", "kz2me6debsqh1.jpeg")).convert("RGB")
os.makedirs(os.path.join(root, "img", "g"), exist_ok=True)
os.makedirs(os.path.join(root, "img", "w"), exist_ok=True)
os.makedirs(os.path.join(root, "results"), exist_ok=True)

# ---- 1. consistency check: every token has one value, words decode to the stated plaintext
report = []
letters = collections.Counter()
tok_count = collections.Counter()
tok_letters = collections.defaultdict(set)
decoded_lines = []
for li, (y0, y1, ink, words) in enumerate(LINES):
    out = []
    for wi, word in enumerate(words):
        s = ""
        for (x0, x1, plain, tok) in word:
            if tok is None:
                s += plain
                continue
            assert tok in KEY, tok
            assert KEY[tok] == plain, (li, wi, tok, plain)
            tok_letters[tok].add(plain)
            tok_count[tok] += 1
            for ch in plain:
                letters[ch] += 1
            s += KEY[tok]
        out.append(s)
    decoded_lines.append(" ".join(out))
report.append("Decoded from glyph tokens via KEY:")
report += ["  " + l for l in decoded_lines]
report.append("")
report.append("Glyphs (letters/ligatures): %d, plaintext letters: %d" % (sum(tok_count.values()), sum(letters.values())))
report.append("Token counts: " + ", ".join(f"{t}={n}" for t, n in tok_count.most_common()))
report.append("Letter counts: " + ", ".join(f"{c}={n}" for c, n in sorted(letters.items())))
report.append("Letters not attested: " + "".join(c for c in "abcdefghijklmnopqrstuvwxyz" if c not in letters))
# one token -> one value is enforced by KEY being a dict; check the reverse (letters with >1 glyph form)
rev = collections.defaultdict(list)
for t, v in KEY.items():
    rev[v].append(t)
report.append("Values with more than one glyph class: " + ", ".join(f"{v}: {' '.join(ts)}" for v, ts in rev.items() if len(ts) > 1))
words = [w for l in decoded_lines for w in l.replace("/", " ").split() if w.isalpha()]
report.append("Words: %d  %s" % (len(words), " ".join(words)))
open(os.path.join(root, "results", "key_check.txt"), "w").write("\n".join(report) + "\n")
print("\n".join(report))

# ---- 2. note crop for the visualizer
CX0, CY0, CX1, CY1 = 440, 740, 2380, 3300
W = 1000
sc = W / (CX1 - CX0)
note = photo.crop((CX0, CY0, CX1, CY1)).resize((W, round((CY1 - CY0) * sc)), Image.LANCZOS)
note.save(os.path.join(root, "img", "note.jpg"), quality=86)

def enh(im):
    return ImageEnhance.Contrast(im).enhance(1.6)

# ---- 3. glyph crops, word crops, json
data = {"note": {"w": note.width, "h": note.height}, "lines": []}
overlay = note.copy()
dr = ImageDraw.Draw(overlay)
try:
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 13)
except Exception:
    font = None
for li, (y0, y1, ink, words) in enumerate(LINES):
    L = {"ink": ink, "words": []}
    for wi, word in enumerate(words):
        wx0 = min(g[0] for g in word); wx1 = max(g[1] for g in word)
        pad = 10
        wim = enh(photo.crop((wx0 - pad, y0 - 8, wx1 + pad, y1 + 8)))
        hh = 64
        wim = wim.resize((max(1, round(wim.width * hh / wim.height)), hh), Image.LANCZOS)
        wname = f"w/{li:02d}_{wi}.jpg"
        wim.save(os.path.join(root, "img", wname), quality=85)
        Wd = {"img": wname, "glyphs": []}
        for gi, (x0, x1, plain, tok) in enumerate(word):
            gname = f"g/{li:02d}_{wi}_{gi}.jpg"
            gim = enh(photo.crop((x0 - 4, y0 - 6, x1 + 4, y1 + 6)))
            gim = gim.resize((max(1, round(gim.width * 56 / gim.height)), 56), Image.LANCZOS)
            gim.save(os.path.join(root, "img", gname), quality=88)
            bx = [round((x0 - CX0) * sc, 1), round((y0 - CY0) * sc, 1), round((x1 - x0) * sc, 1), round((y1 - y0) * sc, 1)]
            Wd["glyphs"].append({"p": plain, "t": tok, "img": gname, "box": bx})
            col = (220, 30, 30) if tok else (120, 120, 120)
            dr.rectangle([bx[0], bx[1], bx[0] + bx[2], bx[1] + bx[3]], outline=col)
            dr.text((bx[0] + 1, bx[1] + bx[3] + 1), plain, fill=col, font=font)
        L["words"].append(Wd)
    data["lines"].append(L)
data["key"] = KEY
data["reading"] = READING
json.dump(data, open(os.path.join(root, "results", "glyphs.json"), "w"), ensure_ascii=False, indent=1)
overlay.save(os.path.join(root, "results", "overlay_check.jpg"), quality=85)
print("wrote", os.path.join(root, "results", "glyphs.json"))
