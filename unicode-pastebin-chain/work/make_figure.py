"""Render img/chain.png: the five layers of the puzzle, one band each.
Usage: python3.11 -I make_figure.py <results/layers.json> <out.png>
"""
import sys, json, textwrap
from PIL import Image, ImageDraw, ImageFont
r = json.load(open(sys.argv[1]))
F = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 22)
FB = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 24, index=1)
FS = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 17)
W = 1500
bands = [
    ('Pastebin x0Ehr8Vj (4,594 chars)', r['L0'][:216], '#7a5c00'),
    ('Layer 1: read U+ code points (919 chars)', r['L1'][:216], '#7a5c00'),
    ('Layer 2: read U+ code points again (184 chars)', r['L2'], '#a4400f'),
    ('Layer 3: undo letter substitution -> standard Base32', r['L3'], '#6a4ce2'),
    ('Layer 4: Base32 decode -> Swedish spelling alphabet', r['L4'], '#0b6e4f'),
    ('Plaintext: first letters, (mellanslag) = space', r['plain'], '#0b6e4f'),
]
pad = 28; y = pad
lines_all = []
for title, txt, col in bands:
    wrapped = textwrap.wrap(txt, 105 if 'Plain' not in title else 60) or ['']
    if title.startswith('Pastebin') or title.startswith('Layer 1'):
        wrapped = wrapped[:2]; wrapped[-1] += ' ...'
    lines_all.append((title, wrapped, col))
H = pad
for t, w, c in lines_all: H += 34 + 30 * len(w) + 30
img = Image.new('RGB', (W, H), '#fafaf8'); d = ImageDraw.Draw(img)
for i, (t, w, c) in enumerate(lines_all):
    d.text((pad, y), t, font=FS, fill='#666662'); y += 28
    font = FB if t.startswith('Plain') else F
    for ln in w:
        d.text((pad + 10, y), ln, font=font, fill=c); y += 30
    y += 10
    if i < len(lines_all) - 1:
        d.line((pad, y, W - pad, y), fill='#dcdcd4', width=1)
    y += 20
img.save(sys.argv[2], optimize=True)
print(img.size)
