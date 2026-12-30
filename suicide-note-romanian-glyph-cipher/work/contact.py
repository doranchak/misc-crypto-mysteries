"""Contact sheet: every instance of each glyph class, for consistency checks.
Usage: python3.11 -I work/contact.py SRC glyph_boxes.json OUT.png [classes]"""
import sys, json
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
KEY = dict(a='l', b='a', c='m', d='o', e='e', f='n', g='t', h='u', i='p', j='r', k='i', l='v', m='c', n='ă',
           o='d', p='z', q='g', r='s/ș', s='î/â', t='j', u='f', v='b', w='ț')
src = ImageEnhance.Contrast(Image.open(sys.argv[1]).convert('RGB')).enhance(1.4)
G = json.load(open(sys.argv[2]))
want = sys.argv[4] if len(sys.argv) > 4 else ''.join(sorted(KEY))
font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Unicode.ttf', 16)
S = 3; rows = []
for c in want:
    inst = [g for g in G if g['cls'] == c]
    tiles = []
    for g in inst[:24]:
        t = src.crop((g['x0'] - 2, g['y0'], g['x1'] + 2, g['y1'])).resize(((g['x1'] - g['x0'] + 4) * S, (g['y1'] - g['y0']) * S))
        tiles.append(t)
    W = 70 + sum(t.width + 6 for t in tiles); H = max(t.height for t in tiles) + 4
    row = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(row)
    d.text((4, 4), f'{c}={KEY[c]}\n({len(inst)})', fill='black', font=font)
    x = 70
    for t in tiles: row.paste(t, (x, 2)); x += t.width + 6
    rows.append(row)
out = Image.new('RGB', (max(r.width for r in rows), sum(r.height for r in rows)), 'white')
y = 0
for r in rows: out.paste(r, (0, y)); y += r.height
out.save(sys.argv[3])
