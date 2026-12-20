#!/usr/bin/env python3
"""Draw every reading path from results/solution.json on the photo (sanity check)."""
import json, os
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sol = json.load(open(os.path.join(ROOT, 'results', 'solution.json')))
im = Image.open(os.path.join(ROOT, 'src', 'friend-secret-codes-card.png')).convert('RGB')
d = ImageDraw.Draw(im)
col = {'1a': (230, 60, 20), '1b': (20, 120, 220), '1c': (150, 40, 180), '2a': (20, 150, 60), '2b': (220, 120, 0), '3': (200, 0, 120)}
for k in ('1a', '1b', '1c'):
    pts = sol[k]['pts']
    d.line([tuple(p) for p in pts], fill=col[k], width=6)
    for i, (x, y) in enumerate(pts):
        d.ellipse((x-14, y-14, x+14, y+14), outline=col[k], width=5)
pts = [(i['x'], i['y']) for i in sol['2a']['items'] if i]
for x, y in pts: d.ellipse((x-30, y-30, x+30, y+30), outline=col['2a'], width=5)
for ln in sol['2b']['lines']:
    p = [(c['x'], c['y']) for c in ln][::-1]
    d.line(p, fill=col['2b'], width=5)
for it in sol['3']['items']:
    d.rectangle(it['bbox'], outline=col['3'], width=5)
    x, y = it['num']; d.ellipse((x-25, y-25, x+25, y+25), outline=col['3'], width=4)
for x, y in sol['3']['blanks']: d.ellipse((x-20, y-20, x+20, y+20), outline=col['3'], width=4)
im = im.resize((im.width // 2, im.height // 2))
im.save(os.path.join(ROOT, 'results', 'paths_overlay.jpg'), quality=85)
