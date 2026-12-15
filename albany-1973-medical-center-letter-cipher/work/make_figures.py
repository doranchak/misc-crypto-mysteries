"""Report figures:
  img/glyphs/gNN.png         - one crop per glyph from img/albany-cipher-closeup.jpg (Lafferty 2012 p.427 via Pelling)
  img/glyph-grid.png         - numbered sheet of all 51 glyphs
  img/fbi-redaction-cells.png- typewriter-cell grid over the FBI 1973-08-10 decryption, with candidate name widths
usage: make_figures.py FBI_SNIPPET_PNG   (crop of the FBI Laboratory report, public FBI Vault page)"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
from glyph_boxes import BOXES
from transcription import MINE, FBI

im = Image.open(os.path.join(ROOT, "img", "albany-cipher-closeup.jpg")).convert("L")
os.makedirs(os.path.join(ROOT, "img", "glyphs"), exist_ok=True)
H = 84
for i, (x0, y0, x1, y1) in enumerate(BOXES, 1):
    c = im.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(1.2))
    c = c.resize((max(1, round(c.width * H / c.height)), H), Image.LANCZOS)
    c.save(os.path.join(ROOT, "img", "glyphs", f"g{i:02d}.png"), optimize=True)

# numbered grid
font = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 18)
cell = 150; cols = 10
rows = (51 + cols - 1) // cols
sheet = Image.new("L", (cols * cell, rows * (cell + 26)), 255); d = ImageDraw.Draw(sheet)
plain = "CON???????LY" + FBI[12:]
plain = "CONxxExHENLY" + FBI[12:]
for i, (x0, y0, x1, y1) in enumerate(BOXES):
    c = im.crop((x0, y0, x1, y1)); c.thumbnail((cell - 12, cell - 12))
    cx = (i % cols) * cell; cy = (i // cols) * (cell + 26)
    sheet.paste(c, (cx + 6, cy + 24))
    lab = plain[i] if plain[i] != "x" else "?"
    d.text((cx + 6, cy + 2), f"{i+1}", fill=0, font=font)
    d.text((cx + cell - 30, cy + 2), lab, fill=0 if i >= 12 else 90, font=font)
sheet.save(os.path.join(ROOT, "img", "glyph-grid.png"), optimize=True)

# FBI redaction cell figure
fbi = Image.open(sys.argv[1]).convert("RGB")
PITCH, X_THIS, X_ALBANY, X_BOX = 10.43, 174, 321, 162
crop = fbi.crop((140, 120, 560, 185)); S = 3
crop = crop.resize((crop.width * S, crop.height * S), Image.LANCZOS)
W = crop.width; fig = Image.new("RGB", (W, crop.height + 270), "white"); fig.paste(crop, (0, 0))
d = ImageDraw.Draw(fig); f2 = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 22)
def X(x): return (x - 140) * S
for k in range(-2, 24):
    x = X(X_THIS + k * PITCH)
    d.line([(x, 0), (x, crop.height)], fill=(47, 111, 208) if k else (11, 110, 79), width=1)
d.line([(X(X_BOX), 0), (X(X_BOX), crop.height)], fill=(200, 60, 20), width=3)
d.line([(X(X_ALBANY), 0), (X(X_ALBANY), crop.height)], fill=(200, 60, 20), width=3)
y = crop.height + 10
f17 = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 17)
d.text((6, y), f"pitch {PITCH} px (measured on THIS ONLY THE BEGINNING). ALBANY begins {(X_ALBANY-X_THIS)/PITCH:.2f} cells right of the", fill=(0, 0, 0), font=f17)
d.text((6, y + 20), f"THIS margin (green line) and {(X_ALBANY-X_BOX)/PITCH:.2f} cells right of the redaction box's left edge (red line).", fill=(0, 0, 0), font=f17)
y += 20
cands = ["CONNIE HENLY ", "CONNIE  HENLY ", "CONNIE SHENLY ", "CONNIE S HENLY ", "CONNIE S. HENLY "]
for j, s in enumerate(cands):
    yy = y + 34 + j * 40
    start = X_ALBANY - len(s) * PITCH       # right-align so that ALBANY follows
    for k, ch in enumerate(s):
        x0 = X(start + k * PITCH)
        d.rectangle([x0, yy, x0 + PITCH * S - 2, yy + 30], outline=(200, 200, 200), fill=(236, 236, 236) if ch != " " else (255, 255, 255))
        d.text((x0 + 6, yy + 2), ch, fill=(0, 0, 0), font=f2)
    d.text((X(X_ALBANY) + 8, yy + 2), "ALBANY", fill=(120, 120, 120), font=f2)
    off = (start - X_THIS) / PITCH; ov = (start - X_BOX) / PITCH
    where = "aligned with THIS" if abs(off) < 0.3 else (f"{off:.1f} cells right of THIS" if off > 0 else f"{-off:.1f} cells left of THIS")
    box = f"box overhang {ov:.1f}" if ov >= 0 else f"sticks out {-ov:.1f} past box"
    d.text((X(X_ALBANY) + 110, yy + 4), f"{where}; {box}", fill=(0, 0, 0), font=f17)
fig.save(os.path.join(ROOT, "img", "fbi-redaction-cells.png"), optimize=True)
print("ok")

# glyph 7 (and 4, 5) beside the circle symbols of the decrypted part
sel = [(4, "glyph 4 (name)"), (5, "glyph 5 (name)"), (7, "glyph 7 (name)"), (21, "21 = D"), (22, "22 = I"), (34, "34 = I"),
       (46, "46 = I"), (49, "49 = I"), (35, "35 = S"), (31, "31 = R"), (29, "29 = T"), (32, "32 = T"), (40, "40 = T")]
cellw, cellh = 170, 200
fig = Image.new("L", (cellw * 7, (cellh + 30) * 2), 255); d = ImageDraw.Draw(fig)
f15 = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 15)
for k, (g, lab) in enumerate(sel):
    x0, y0, x1, y1 = BOXES[g - 1]
    c = im.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(1.6)); c.thumbnail((cellw - 14, cellh - 14))
    cx = (k % 7) * cellw; cy = (k // 7) * (cellh + 30)
    fig.paste(c, (cx + 7, cy + 26)); d.text((cx + 7, cy + 4), lab, fill=0 if g > 12 else 60, font=f15)
fig.save(os.path.join(ROOT, "img", "name-glyphs-vs-circles.png"), optimize=True)
