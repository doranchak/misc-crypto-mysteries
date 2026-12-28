"""Interlinear figure: each line of the original image with the decoded sound under every symbol.
Row 1 (red): consonant glyphs.  Row 2 (blue): vowel columns (· = syllable-break dot, green = punctuation).
Row 3: the English word.  Roman-numeral words get their letters in row 1 and the value in row 3.
Usage: python3.11 -I work/render_decoded.py   (after work/solution.py)  -> img/decoded_interlinear.png"""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda p: os.path.join(ROOT, p)
T = json.load(open(R('results/transcription_orig_v1.json')))
SOL = json.load(open(R('results/solution.json')))
S = T['S']
im = Image.open(R('src/user-supplied/original_1920x1080.png')).convert('RGB')
FONT = '/System/Library/Fonts/Supplemental/Arial Unicode.ttf'
fC = ImageFont.truetype(FONT, 30)
fV = ImageFont.truetype(FONT, 26)
fW = ImageFont.truetype(FONT, 27)
fN = ImageFont.truetype(FONT, 22)
fP = ImageFont.truetype(FONT, 46)

TOP, BAND, ANN = 16, 118, 118
PITCH = BAND + ANN
W, H = 1920, 30 + 7 * PITCH
out = Image.new('RGB', (W, H), (250, 249, 245))
dr = ImageDraw.Draw(out)

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import solution as so

words = SOL['words']
wi = 0
for li, seq in enumerate(T['lines']):
    Y = round(seq[0]['Y']) if seq else 75
    oy = 30 + li * PITCH
    out.paste(im.crop((0, Y - TOP, W, Y - TOP + BAND)), (0, oy))
    dr.text((6, oy + 2), 'L%d' % (li + 1), fill=(90, 90, 90), font=fN)
    r1, r2, r3 = oy + BAND + 4, oy + BAND + 40, oy + BAND + 78
    # group items into words
    groups = {}
    for it in seq:
        groups.setdefault(it['word'], []).append(it)
    for w in sorted(groups):
        items = groups[w]
        gloss = words[wi]['gloss']; wi += 1
        xs = []
        for it in items:
            pcs = so.decode_item(it)
            if it['k'] == 'G':
                cx = it['x'] + S / 2; xs += [it['x'], it['x'] + S]
                kind, ipa = pcs[0][0], pcs[0][1]
                col = (200, 30, 30) if kind == 'C' else (120, 60, 160)
                dr.text((cx, r1), ipa, fill=col, font=fC, anchor='ma')
            else:
                cx = it['x']; xs += [cx - 8, cx + 8]
                lab = ''.join(p[1] for p in pcs)
                if all(p[0] == 'punct' for p in pcs):
                    dr.text((cx, r2 - 14), lab, fill=(20, 130, 60), font=fP, anchor='ma')
                else:
                    dr.text((cx, r2), lab, fill=(30, 70, 190), font=fV, anchor='ma')
        x0, x1 = min(xs), max(xs)
        if gloss not in ('.', ',', '\u2014'):
            dr.line((x0, r3 - 6, x1, r3 - 6), fill=(200, 196, 186), width=2)
            dr.text(((x0 + x1) / 2, r3), gloss, fill=(20, 20, 20), font=fW, anchor='ma')
    dr.line((0, oy + PITCH - 4, W, oy + PITCH - 4), fill=(225, 221, 212), width=1)

dr.text((W - 10, 4), 'red = consonant glyph, blue = vowel column (· syllable break), green = punctuation, purple = Roman numeral',
        fill=(90, 90, 90), font=fN, anchor='ra')
out.save(R('img/decoded_interlinear.png'), optimize=True)
print('wrote img/decoded_interlinear.png', out.size)
