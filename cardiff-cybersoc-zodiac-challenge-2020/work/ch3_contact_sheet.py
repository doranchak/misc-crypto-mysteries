# Image-verification sheet: every Challenge-3 cell crop next to the Z408 transcription
# character and the Harden plaintext letter, so each symbol can be checked by eye.
import sys, json
from PIL import Image, ImageDraw, ImageFont
src, cells, keyf, out = sys.argv[1:5]
im = Image.open(src).convert('RGB')
rows = json.load(open(cells)); kk = json.load(open(keyf))
S = 3  # upscale
cw, ch = 34 * S, 38 * S + 34
sheet = Image.new('RGB', (17 * cw + 20, 8 * ch + 20), 'white')
d = ImageDraw.Draw(sheet)
f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Courier New Bold.ttf', 20)
for r in rows:
    i = r['row'] - 1
    for j, (a, b) in enumerate(r['symbols']):
        cx = (a + b) / 2
        yc = (r["y0"] + r["y1"]) // 2; box = (int(cx - 15), yc - 19, int(cx + 15), yc + 19)
        crop = im.crop(box).resize(((box[2] - box[0]) * S, (box[3] - box[1]) * S), Image.LANCZOS)
        x, y = 10 + j * cw, 10 + i * ch
        sheet.paste(crop, (x, y))
        t = kk['rows'][i][j]; p = kk['plain'][i][j]
        d.text((x + 8, y + crop.size[1] + 4), t, fill=(200, 0, 0), font=f)
        d.text((x + 50, y + crop.size[1] + 4), p, fill=(0, 0, 200), font=f)
sheet.save(out)
print(sheet.size)
