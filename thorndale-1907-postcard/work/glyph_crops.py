# Crop example images of every glyph type (and a downscaled photo for the page).
import json, os
from collections import defaultdict
from PIL import Image
im = Image.open('img/rotated180.jpg').convert('RGB')
T = json.load(open('results/transcription.json'))
os.makedirs('img/glyphs', exist_ok=True)
seen = defaultdict(list)
for l in T['lines']:
    for i, t in enumerate(l['tokens']):
        seen[t['id']].append((l['line'], i, t))
index = {}
for gid, occ in seen.items():
    good = [o for o in occ if not o[2]['flag']] or occ
    picks = good[:3]
    index[gid] = []
    for k, (L, i, t) in enumerate(picks):
        x0, y0, x1, y1 = t['box']
        c = im.crop((x0-6, y0, x1+6, y1))
        h = 64; w = max(16, round(c.width * h / c.height))
        c = c.resize((w, h), Image.LANCZOS)
        name = f'img/glyphs/{gid.replace(".","dot").replace(",","comma").replace("?","q").replace(chr(39),"apos").replace(":-","colon")}_{k}.jpg'
        c.save(name, quality=82)
        index[gid].append(name)
json.dump(index, open('results/glyph_crops.json', 'w'), indent=0)
# page-sized photos
w = 1400
p = im.crop((0, 900, 3024, 3600)); p = p.resize((w, round(p.height * w / p.width)), Image.LANCZOS); p.save('img/rotated_text_1400.jpg', quality=80)
o = Image.open('src/reddit/ye7x50xjj7e91.jpg'); o = o.resize((900, 1200), Image.LANCZOS); o.save('img/original_900.jpg', quality=80)
print(len(index), 'glyph types;', p.size)
