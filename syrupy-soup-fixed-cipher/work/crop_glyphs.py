# Crop glyph exemplars (and a review sheet) from the photo using work/glyph_exemplars.json
import json, sys
from PIL import Image, ImageDraw, ImageFont
im = Image.open(sys.argv[1]).convert('RGB'); ex = json.load(open(sys.argv[2])); outdir = sys.argv[3]
f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 18)
tiles = []
for letter, items in ex.items():
    for k, (label, box) in enumerate(items):
        c = im.crop(tuple(box))
        name = {',':'comma','.':'period',':':'colon'}.get(letter, letter)
        c.save(f'{outdir}/{name}_{k}.jpg', quality=88)
        tiles.append((f'{letter}{k}', c))
if len(sys.argv) > 4:
    H = 220; cols = 10
    rows = (len(tiles)+cols-1)//cols
    sheet = Image.new('RGB', (cols*150, rows*(H+25)), 'white'); d = ImageDraw.Draw(sheet)
    for i,(lab,c) in enumerate(tiles):
        c = c.copy(); c.thumbnail((140, H))
        x, y = (i%cols)*150, (i//cols)*(H+25)
        sheet.paste(c, (x+5, y+22)); d.text((x+5, y+2), lab, fill='red', font=f)
    sheet.save(sys.argv[4])
