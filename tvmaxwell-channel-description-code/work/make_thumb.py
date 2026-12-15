"""Draw img/thumb_panel.png: the three 2019 channel descriptions with the code
letters linked to the initials of the hype tagline they abbreviate.
Run from work/ with a Python that has Pillow.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'img', 'thumb_panel.png')
W, H = 1500, 1000
img = Image.new('RGB', (W, H), (250, 248, 243))
d = ImageDraw.Draw(img)
F = '/System/Library/Fonts/Supplemental/'
sans = lambda s: ImageFont.truetype(F + 'Arial.ttf', s)
bold = lambda s: ImageFont.truetype(F + 'Arial Bold.ttf', s)
mono = lambda s: ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', s)

INK, GREY, RED, BLUE, GREEN = (30, 30, 30), (120, 120, 120), (190, 40, 40), (30, 90, 170), (40, 130, 70)

d.text((40, 30), 'Max Forrest (TVMaxwell) channel description, 2019', font=bold(40), fill=INK)
d.text((40, 82), 'not a cipher: an acronym of the hype tagline it replaced', font=sans(28), fill=GREY)

# row 1: the 20 May 2019 description, initials coloured
words = 'comedy funny laugh hard crying love it original wow fav amaze acty the greatest (on wwweb)'.split()
match = {0: 0, 2: 1, 1: 2, 4: 3, 10: 4, 11: 5, 13: 9, 14: 10, 15: 11}   # word index -> code index (F/L swapped)
d.text((40, 150), '20 May 2019 (Wayback):', font=bold(24), fill=GREY)
x, y = 40, 190
f1 = sans(31)
word_pos = {}
for i, w in enumerate(words):
    lead = 1 if w.startswith('(') else 0
    pre, ini, rest = w[:lead], w[lead], w[lead + 1:]
    d.text((x, y), pre, font=f1, fill=INK); x += d.textlength(pre, font=f1)
    col = BLUE if i in match else INK
    fi = bold(31) if i in match else f1
    d.text((x, y), ini, font=fi, fill=col)
    word_pos[i] = (x + d.textlength(ini, font=fi) / 2, y + 38)
    x += d.textlength(ini, font=fi)
    d.text((x, y), rest + ' ', font=f1, fill=INK); x += d.textlength(rest + ' ', font=f1)

# row 2: the code
d.text((40, 450), '28-30 May 2019 (as quoted on Reddit by u/WealthyandHealthy)', font=bold(24), fill=GREY)
code = 'CLFC-AACA-PGOW8'
fm = mono(64)
x0, y2 = 40, 360
cpos = {}
ci = 0
x = x0
for ch in code:
    col = INK
    if ch.isalpha():
        col = BLUE if ci in match.values() else RED
        cpos[ci] = (x + d.textlength(ch, font=fm) / 2, y2 - 4)
        ci += 1
    elif ch.isdigit():
        col = GREY
    d.text((x, y2), ch, font=fm, fill=col)
    x += d.textlength(ch, font=fm)
d.text((x + 50, y2), 'C-A-WD', font=fm, fill=GREEN)
for wi, k in match.items():
    (ax, ay), (bx, by) = word_pos[wi], cpos[k]
    d.line([(ax, ay), (bx, by)], fill=(120, 160, 210), width=3)

# row 3: the August version
d.text((40, 515), '6 Aug 2019 (Wayback):', font=bold(24), fill=GREY)
d.text((40, 550), 'sketches and short films cawd//clfc-aaca-pgow//mmh8', font=mono(40), fill=INK)

# row 4: reading
d.text((40, 640), 'Reading', font=bold(30), fill=INK)
lines = [
    (BLUE, '9 of 12 letters = initials of the old tagline (F/L swapped): Comedy Laugh Funny Crying –'),
    (BLUE, '   Amaze Acty … – … Greatest On Wwweb   (chance fit: p < 0.001)'),
    (RED, 'red C, A, P = no match in the old tagline (new words, wording unknown)'),
    (GREEN, 'C-A-WD = his roles: Comedy (or Conceived) · Acting · Writing/Directing ("W/D by Me")'),
    (GREY, '"8" stayed at the very end in August (pgow8 → pgow//mmh8): a trailing mark, not part of a key'),
]
y = 690
for col, t in lines:
    d.text((40, y), t, font=sans(28), fill=col)
    y += 52
img.save(OUT)
print('wrote', OUT, img.size)
