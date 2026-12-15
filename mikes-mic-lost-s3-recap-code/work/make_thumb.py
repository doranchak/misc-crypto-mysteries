#!/usr/bin/env python3
"""Thumbnail panel: S3E1 title card (code ISEAEMR), the 23 codes, the decoded text and the map.
Run: /opt/homebrew/bin/python3.11 -I make_thumb.py  -> ../img/thumb_panel.png (1500x1000)"""
import os, json
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, '..', 'img')
sol = json.load(open(os.path.join(HERE, '..', 'results', 'solution.json')))
F = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
FM = '/System/Library/Fonts/Menlo.ttc'
W = Image.new('RGB', (1500, 1000), (250, 248, 242))
d = ImageDraw.Draw(W)
card = Image.open(os.path.join(IMG, 'cards', 'ep01_card.jpg')).resize((880, 495), Image.LANCZOS)
W.paste(card, (20, 20))
mp = Image.open(os.path.join(IMG, 'map_s3_columns_letters.png'))
mp = mp.resize((560, 560), Image.LANCZOS)
W.paste(mp, (920, 20))
f1 = ImageFont.truetype(F, 26)
fm = ImageFont.truetype(FM, 22)
d.text((24, 532), "23 corner codes (one per episode card):", fill=(40, 40, 40), font=f1)
codes = sol['codes']
for i, c in enumerate(codes):
    x = 24 + (i % 8) * 110; y = 572 + (i // 8) * 32
    d.text((x, y), c, fill=(90, 60, 20), font=fm)
d.text((24, 690), "double transposition, keys SHESAIDSHEKNOWSYOURBEARDSFAKETOM + 4815162342  →", fill=(40, 40, 40), font=ImageFont.truetype(F, 22))
pt = sol['plaintext']
lines = ["THIS SERIES MAKES A 121 PIECE SCALE MAP OF THE ISLAND.",
         "HERE ARE THE 23 COORDINATES FOR THE 23 PIECES FROM SEASON 3:",
         "K6 A4 C11 J5 F9 K2 K5 I1 H3 C4 F3 E4 E5 A8 G2 H5 B4 J3 H9 G7 K9 J9 H8"]
fb = ImageFont.truetype(F, 30)
for k, l in enumerate(lines):
    d.text((24, 740 + k * 44), l, fill=(150, 20, 20), font=fb)
d.text((924, 590), "the 23 'flash' boards placed at", fill=(40, 40, 40), font=ImageFont.truetype(F, 22))
d.text((924, 620), "the decoded grid squares", fill=(40, 40, 40), font=ImageFont.truetype(F, 22))
d.text((24, 900), "Mike's Mic – LOST Season 3 recap puzzle (2025)", fill=(60, 60, 60), font=ImageFont.truetype(F, 28))
d.text((24, 945), "solved 2026 by Rhubala (u/Dependent_Sail6811), key 2 by u/ayesha_brown & partypine", fill=(90, 90, 90), font=ImageFont.truetype(F, 22))
W.save(os.path.join(IMG, 'thumb_panel.png'))
print('ok')
