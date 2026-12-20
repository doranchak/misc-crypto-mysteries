"""Hand-picked crops of the recurring building blocks ("atoms") on page No. 25.
Coordinates are in the full-resolution photo src/img/rtbpr4_03_98p3u6qka0981.jpg.
Run: /opt/homebrew/bin/python3.11 -I work/make_atoms.py   -> results/atoms.png
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "src", "img", "rtbpr4_03_98p3u6qka0981.jpg")
ATOMS = [
    ("zigzag run (W/M)", (1225, 2560, 1375, 2655)),
    ("zigzag run (W/M)", (1255, 2810, 1385, 2895)),
    ("triple bar (≡)", (1375, 2565, 1450, 2655)),
    ("bar group (||||)", (2390, 2680, 2470, 2785)),
    ("circle-dot (⊙)", (1812, 2680, 1872, 2740)),
    ("big circle-dot (⊙)", (1430, 3415, 1530, 3535)),
    ("digit + rings (1000)", (1810, 3055, 1975, 3135)),
    ("ring run (ooo)", (1770, 3548, 1905, 3618)),
    ("hash (#)", (2468, 3182, 2532, 3250)),
    ("triple bar (≡)", (2598, 3062, 2658, 3150)),
]


def main():
    im = Image.open(IMG)
    cell_h = 150
    tiles = []
    for label, box in ATOMS:
        c = im.crop(box)
        s = (cell_h - 34) / c.size[1]
        c = c.resize((max(1, int(c.size[0] * s)), cell_h - 34), Image.LANCZOS)
        tiles.append((label, c))
    W = sum(max(c.size[0], 150) + 16 for _, c in tiles[:5])
    W = max(W, sum(max(c.size[0], 150) + 16 for _, c in tiles[5:]))
    out = Image.new("RGB", (W, cell_h * 2 + 10), "white")
    d = ImageDraw.Draw(out)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Unicode.ttf", 15)
    except OSError:
        font = ImageFont.load_default()
    for row in range(2):
        x = 8
        for label, c in tiles[row * 5:(row + 1) * 5]:
            y = row * (cell_h + 5)
            out.paste(c, (x, y + 4))
            d.text((x, y + cell_h - 26), label, fill=(30, 30, 30), font=font)
            x += max(c.size[0], 150) + 16
    out.save(os.path.join(ROOT, "results", "atoms.png"))
    print(out.size)


if __name__ == "__main__":
    main()
