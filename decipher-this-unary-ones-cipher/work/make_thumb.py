#!/usr/bin/env python3
"""Draw img/thumb_panel.png: run lengths as bars with the decoded character
under each bar.  Needs Pillow:  /opt/homebrew/bin/python3.11 -I work/make_thumb.py
"""
import json, os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
post = json.load(open(os.path.join(ROOT, 'src', 'arcticshift_post_4aynhw.json')))['data'][0]
runs = [len(t) for t in post['selftext'].split() if t != '0']

TABLE = {i + 1: chr(97 + i) for i in range(26)}
TABLE.update({27 + d: str(d) for d in range(10)})
TABLE.update({37: ':', 38: '/', 39: '.', 41: '/'})
BAD = {7: 'z', 38: 'e', 53: 'e'}          # 1-based positions -> intended char

W, H = 1200, 800
S = 2                                      # supersample
img = Image.new('RGB', (W * S, H * S), '#ffffff')
d = ImageDraw.Draw(img)


def font(path, size, idx=0):
    try:
        return ImageFont.truetype(path, size * S, index=idx)
    except Exception:
        return ImageFont.load_default()


HEL = '/System/Library/Fonts/Helvetica.ttc'
MEN = '/System/Library/Fonts/Menlo.ttc'
f_title = font(HEL, 34, 1)
f_sub = font(HEL, 20)
f_mono = font(MEN, 15)
f_lab = font(MEN, 17, 1)
f_num = font(MEN, 11)
f_url = font(MEN, 25, 1)

INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'
BLUE, ORANGE = '#257de0', '#f47230'

d.text((40 * S, 28 * S), '“Decipher This”  (r/decipher, 2016)', font=f_title, fill=INK)
d.text((40 * S, 74 * S), 'u/OmgItsPanCake posted 53 runs of 1s separated by 0s. '
       'Run length = A1Z26, 27-36 = digits 0-9, 37-41 = punctuation.', font=f_sub, fill=INK2)
raw = post['selftext'].split('\n')[0]
n = len(raw)
while d.textlength(raw[:n] + ' …', font=f_mono) > (W - 80) * S:
    n -= 1
d.text((40 * S, 108 * S), raw[:n] + ' …', font=f_mono, fill='#8a8a8a')

# bar chart
x0, base, unit = 46, 590, 10.4
step = (W - 2 * x0) / len(runs)
bw = step - 5
for gy in (10, 20, 30, 40):
    y = base - gy * unit
    d.line([(x0 * S, y * S), ((W - x0) * S, y * S)], fill=GRID, width=1 * S)
    d.text(((x0 - 30) * S, (y - 8) * S), str(gy), font=f_num, fill=INK2)
d.line([(x0 * S, base * S), ((W - x0) * S, base * S)], fill='#bdbdbd', width=1 * S)
for i, v in enumerate(runs):
    pos = i + 1
    x = x0 + i * step + 2.5
    col = ORANGE if pos in BAD else BLUE
    top = base - v * unit
    r = min(4, bw / 2)
    d.rounded_rectangle([x * S, top * S, (x + bw) * S, base * S], radius=int(r * S), fill=col)
    # square off the baseline end
    d.rectangle([x * S, (base - r) * S, (x + bw) * S, base * S], fill=col)
    d.text(((x + bw / 2) * S, (top - 3) * S), str(v), font=f_num, fill=INK2, anchor='ms')
    ch = TABLE.get(v, '?')
    d.text(((x + bw / 2) * S, (base + 22) * S), ch, font=f_lab, fill=INK, anchor='ms')
    if pos in BAD:
        d.text(((x + bw / 2) * S, (base + 42) * S), BAD[pos], font=f_lab, fill=ORANGE, anchor='ms')

d.text((40 * S, 652 * S), 'orange = miscounted run (OP wrote y for z, c for e twice); '
       'corrected letter shown underneath', font=f_sub, fill=INK2)
d.text((40 * S, 700 * S), '= http://zqktlwi4fecvo6ri.onion/wiki/index.php/Main_Page',
       font=f_url, fill=INK)
d.text((40 * S, 744 * S), 'the c. 2014-2017 address of The Hidden Wiki, a Tor link directory '
       '(dead since v2 onions were retired in 2021)', font=f_sub, fill=INK2)

img = img.resize((W, H), Image.LANCZOS)
out = os.path.join(ROOT, 'img', 'thumb_panel.png')
img.save(out)
print('wrote', out, img.size)
