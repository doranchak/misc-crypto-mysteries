"""One line at 3x in two rows, 5-px ruler, current glyph boxes with letters inside.
Usage: python3.11 -I work/check_line.py SRC glyph_boxes.json LINE OUT.png"""
import sys, json
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
KEY = dict(a='l', b='a', c='m', d='o', e='e', f='n', g='t', h='u', i='p', j='r', k='i', l='v', m='c', n='ă',
           o='d', p='z', q='g', r='s', s='î', t='j', u='f', v='b', w='ț')
src = ImageEnhance.Contrast(Image.open(sys.argv[1]).convert('RGB')).enhance(1.4)
G = [g for g in json.load(open(sys.argv[2])) if g['line'] == int(sys.argv[3])]
font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Unicode.ttf', 16)
S = 3
y0 = min(g['y0'] for g in G) - 6; y1 = max(g['y1'] for g in G) + 6
X0 = min(g['x0'] for g in G) - 8; X1 = max(g['x1'] for g in G) + 8
mid = (X0 + X1) // 2
rows = []
for a, b in [(X0, mid + 10), (mid - 10, X1)]:
    st = src.crop((a, y0, b, y1)).resize(((b - a) * S, (y1 - y0) * S), Image.LANCZOS)
    c = Image.new('RGB', (st.width, st.height + 20), 'white'); c.paste(st, (0, 20))
    d = ImageDraw.Draw(c)
    for x in range(a, b):
        if x % 5 == 0:
            d.line([((x - a) * S, 12 if x % 10 else 0), ((x - a) * S, 20)], fill='red')
            if x % 10 == 0: d.text(((x - a) * S + 2, 0), str(x), fill='red', font=font)
    for i, g in enumerate(G):
        if g['x1'] < a or g['x0'] > b: continue
        col = ['#d00', '#00c'][i % 2]
        d.rectangle([(g['x0'] - a) * S, (g['y0'] - y0) * S + 20, (g['x1'] - a) * S - 1, (g['y1'] - y0) * S + 20], outline=col, width=2)
        d.text(((g['x0'] - a) * S + 3, (g['y0'] - y0) * S + 21), KEY.get(g['cls'], g['cls']), fill=col, font=font)
    rows.append(c)
out = Image.new('RGB', (max(r.width for r in rows), sum(r.height for r in rows)), 'white')
y = 0
for r in rows: out.paste(r, (0, y)); y += r.height
out.save(sys.argv[4])
