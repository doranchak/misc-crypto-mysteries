# Builds img/thumb_panel.png: scan of lines 1-8 above the typed reading of the same lines.
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
scan = Image.open(os.path.join(HERE, '..', 'img', '6LfCC2M.jpg')).convert('RGB')
crop = scan.crop((30, 0, 762, 432))           # header + lines 2-8
W, H = 1500, 1000
canvas = Image.new('RGB', (W, H), (251, 250, 247))
s = 980 / crop.width
crop = crop.resize((int(crop.width * s), int(crop.height * s)), Image.LANCZOS)
canvas.paste(crop, (20, 20))
d = ImageDraw.Draw(canvas)
d.rectangle((19, 19, 20 + crop.width, 20 + crop.height), outline=(200, 195, 185), width=2)
G = '/System/Library/Fonts/Supplemental/'
title = ImageFont.truetype(G + 'Georgia Bold.ttf', 40)
body = ImageFont.truetype(G + 'Georgia.ttf', 32)
ital = ImageFont.truetype(G + 'Georgia Italic.ttf', 26)
x = 1030
d.text((x, 30), 'Not a cipher:', font=title, fill=(47, 107, 85))
d.text((x, 80), 'English cursive,', font=title, fill=(31, 35, 40))
d.text((x, 130), 'Tuesday Aug. 17,', font=title, fill=(31, 35, 40))
d.text((x, 180), '1875', font=title, fill=(31, 35, 40))
side = ['Page 1 of 8 of a letter', 'to "My dear Wife",', 'a 1974 photocopy', 'posted to r/cryptography', 'in 2013 (u/Chrondor7).', '', 'Page 1 read in full;', 'a few words uncertain.']
for i, t in enumerate(side):
    d.text((x, 250 + i * 36), t, font=ital, fill=(102, 112, 133))
lines = ['7 P.M.  Tuesday Aug. 17.   My dear Wife,  I think I wrote you from Lima',
         'a brief letter, telling you all I then knew about matters there, I do',
         'know much more now. On Saturday morning last I went to Piqua, O., &',
         'there that night at 10. Arriving here Sunday night, I found Ellen some',
         'little better, only so she does not require quite so much care &',
         'watching, but paralized on one side she has to [be] assisted in moving...']
y = 20 + crop.height + 30
for t in lines:
    d.text((30, y), t, font=body, fill=(31, 35, 40)); y += 54
canvas.save(os.path.join(HERE, '..', 'img', 'thumb_panel.png'))
print(canvas.size, 20 + crop.height)
