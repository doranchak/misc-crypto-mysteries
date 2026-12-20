# Draw pair boxes + decoded letters on the photo (results/overlay.jpg) and export pair boxes for the report.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
from solution import KEY
here = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(here, '../src/img.jpg')).convert('RGB')
boxes = json.load(open(os.path.join(here, '../results/glyph_boxes.json')))
X0, Y0, X1, Y1 = 60, 380, 4120, 2080          # crop of the written area
im = im.crop((X0, Y0, X1, Y1))
d = ImageDraw.Draw(im)
font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 64)
small = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 34)
pairboxes = []
order = 0
seq = []
for li, line in enumerate(boxes):
    pb = []
    for k in range(0, len(line), 2):
        a, b = line[k], line[k + 1]
        x = min(a['x'], b['x']) - X0; y = min(a['y'], b['y']) - Y0
        x2 = max(a['x'] + a['w'], b['x'] + b['w']) - X0; y2 = max(a['y'] + a['h'], b['y'] + b['h']) - Y0
        pb.append(dict(x=x, y=y, x2=x2, y2=y2, p=a['g'] + b['g']))
    if li % 2 == 1:
        pb = pb[::-1]
    for q in pb:
        q['line'] = li + 1; q['n'] = order; order += 1
        v = KEY[q['p']]
        q['v'] = v
        col = (200, 40, 40) if li % 2 == 0 else (230, 120, 0)
        if v.startswith(' '):
            col = (110, 110, 110)
        d.rectangle([q['x'] - 6, q['y'] - 6, q['x2'] + 6, q['y2'] + 6], outline=col, width=5)
        lab = '·' if v.startswith(' ') else v
        tw = d.textlength(lab, font=font)
        d.text(((q['x'] + q['x2']) / 2 - tw / 2, q['y'] - 82), lab, fill=col, font=font)
        seq.append(q)
    # direction arrow at line start
    ys = sum(q['y'] for q in pb) / len(pb)
    arrow = '→' if li % 2 == 0 else '←'
    d.text((5, ys - 30), f'{li+1}', fill=(0, 0, 0), font=small)
im2 = im.resize((im.width * 45 // 100, im.height * 45 // 100), Image.LANCZOS)
im2.save(os.path.join(here, '../results/overlay.jpg'), quality=88)
# plain crop for the report's interactive viewer
im0 = Image.open(os.path.join(here, '../src/img.jpg')).convert('RGB').crop((X0, Y0, X1, Y1))
im0 = im0.resize((im0.width * 45 // 100, im0.height * 45 // 100), Image.LANCZOS)
im0.save(os.path.join(here, '../results/photo_crop.jpg'), quality=88)
json.dump(dict(scale=0.45, crop=[X0, Y0, X1, Y1], w=im0.width, h=im0.height,
               pairs=[{k: q[k] for k in ('x', 'y', 'x2', 'y2', 'p', 'line', 'n', 'v')} for q in seq]),
          open(os.path.join(here, '../results/pair_boxes.json'), 'w'))
print(im2.size, len(seq))
