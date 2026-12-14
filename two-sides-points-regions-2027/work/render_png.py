"""Draw results/figure_n10.json to img/n10_regions.png (colours = number of sides, same palette as the report)."""
import json, os
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(H, '..', 'results', 'figure_n10.json')))
S = 4  # supersampling
pal = {3: '#257de0', 4: '#f47230', 5: '#00b894', 6: '#f2a600', 7: '#ee7fac', 8: '#008a17', 9: '#6a4ce2', 10: '#ec4647'}
im = Image.new('RGB', (1000 * S, 1150 * S), 'white'); dr = ImageDraw.Draw(im)
for f in d['faces']:
    dr.polygon([(x * S, y * S) for x, y in f['p']], fill=pal[min(f['k'], 10)])
for x0, y0, x1, y1 in d['segs']:
    dr.line([(x0 * S, y0 * S), (x1 * S, y1 * S)], fill='#26241f', width=int(1.1 * S))
dr.polygon([(500 * S, 40 * S), (40 * S, 1110 * S), (960 * S, 1110 * S)], outline='#1d1d1b', width=3 * S)
for x, y, m in d['multi']:
    r = (1.3 + 0.9 * m) * S
    dr.ellipse([x * S - r, y * S - r, x * S + r, y * S + r], fill='white', outline='#1d1d1b', width=int(1.3 * S))
im = im.resize((1000, 1150), Image.LANCZOS)
im.save(os.path.join(H, '..', 'img', 'n10_regions.png'))
print('saved', im.size)
