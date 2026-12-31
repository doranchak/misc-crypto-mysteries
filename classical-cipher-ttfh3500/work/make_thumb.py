"""Draw ../img/thumb_src.png (1200x800) for the README grid: letters 74-93 around the first key slip.
Run: /opt/homebrew/bin/python3.11 make_thumb.py"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import solve
ct = open(os.path.join(H, 'ct.txt')).read().strip(); L = ct.replace('?', '')
PT = solve.run(ct, 'dec').replace('?', ''); kp = solve.key_positions(len(L), solve.SLIPS)
W, Hh = 1200, 800
im = Image.new('RGB', (W, Hh), '#fafaf8'); d = ImageDraw.Draw(im)
mono = lambda s: ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', s, index=1)
sans = lambda s: ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', s, index=1)
def ctext(x, y, t, f, fill):
    w = d.textlength(t, font=f); d.text((x - w/2, y), t, font=f, fill=fill)
ctext(W/2, 52, 'QUAGMIRE III', sans(76), '#1d1d1b')
ctext(W/2, 150, 'alphabet GIRASOL  ·  key SUN', sans(52), '#0b6e4f')
lo, hi = 76, 94; cw = 60; x0 = (W - cw*(hi-lo)) / 2
KC = {'S': '#2f6db5', 'U': '#c0601a', 'N': '#3c8a35'}
rows = [('cipher', 300), ('key', 390), ('plain', 480)]
for i in range(lo, hi):
    x = x0 + (i-lo)*cw
    d.rounded_rectangle((x+3, 285, x+cw-3, 560), 8, fill='#dcebff' if i < 86 else '#ffe2cc')
    ctext(x+cw/2, 300, L[i], mono(50), '#1d1d1b')
    k = solve.KEY[kp[i]]; ctext(x+cw/2, 392, k, mono(44), KC[k])
    ctext(x+cw/2, 480, PT[i], mono(50), '#1d1d1b')
xs = x0 + (86-lo)*cw
d.rectangle((xs-4, 270, xs+4, 575), fill='#a4400f')
ctext(xs, 590, 'key skips 2', sans(40), '#a4400f')
ctext(W/2, 690, '…SEEKING IT  |  X IF KNOWLEDGE IS GAINED…', sans(40), '#6b6b66')
im.save(os.path.join(H, '..', 'img', 'thumb_src.png')); print('ok')
