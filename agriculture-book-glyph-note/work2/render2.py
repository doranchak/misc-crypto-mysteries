"""Render numbered boxes per line for the real photo, with hint labels from the first-image transcription."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
boxes = json.load(open(HERE + '/results2/boxes2.json'))
old = json.load(open(HERE + '/results/glyphs.json'))
im = Image.open(HERE + '/images/photo2.png').convert('RGB')
f1 = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 17)
f2 = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 13)
S = 0.86
for name, gl in boxes.items():
    og = old[name]; ox0 = og[0][1][0]; ox1 = og[-1][1][2]
    orel = [((g[1][0] + g[1][2]) / 2 - ox0) / (ox1 - ox0) for g in og]
    nx0 = gl[0][0]; nx1 = gl[-1][2]
    y0 = min(g[1] for g in gl) - 6; y1 = max(g[3] for g in gl) + 6
    x0 = max(0, nx0 - 10); x1 = min(im.width, nx1 + 10)
    crop = im.crop((x0, y0, x1, y1)); crop = crop.resize((int(crop.width * S), int(crop.height * S)))
    H = crop.height + 22 + 18
    cv = Image.new('RGB', (crop.width, H), 'white'); cv.paste(crop, (0, 22)); d = ImageDraw.Draw(cv)
    for i, g in enumerate(gl):
        a = (g[0] - x0) * S; b = (g[2] - x0) * S
        d.rectangle([a, 22 + (g[1] - y0) * S, b, 22 + (g[3] - y0) * S], outline=(255, 0, 0))
        d.text((a, 2), str(i + 1), fill=(200, 0, 0), font=f1)
        r = ((g[0] + g[2]) / 2 - nx0) / (nx1 - nx0); j = int(np.argmin([abs(r - q) for q in orel]))
        d.text((a, H - 16), og[j][0][:5], fill=(0, 90, 0), font=f2)
    cv.save(HERE + f'/results2/strips/strip_{name}.jpg', quality=85)
print('ok')
