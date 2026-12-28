"""Side-by-side zoomed crops: original | candidate re-drawn | automatic reading re-drawn, with cost."""
import sys, json
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import numpy as np
from PIL import Image, ImageDraw
import render as R

img = np.array(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)
cand = R.encode(open(sys.argv[2]).read().strip())
ab = json.load(open(sys.argv[3]))['state']
out = sys.argv[4]
glyphs = [int(x) for x in sys.argv[5].split(',')]
pos = R.layout(244)
g0, g1 = min(glyphs), max(glyphs)
x0 = pos[g0][0] - 30; x1 = pos[g1][0] + 70; y0 = pos[g0][1] - 12; y1 = y0 + 100
gl = [g for g in range(max(0, g0 - 2), min(244, g1 + 3)) if pos[g][1] == pos[g0][1]]
panels = [img[y0:y1, x0:x1]]
for st in (cand, ab):
    panels.append(R.render_window(st, gl, pos, (x0, y0 - 1, x1, y1 - 1)))
costs = [float(np.abs(panels[0] - p).sum()) for p in panels[1:]]
sep = np.full((y1 - y0, 4, 3), 128, np.float32)
row = np.concatenate([panels[0], sep, panels[1], sep, panels[2]], 1)
im = Image.fromarray(row.clip(0, 255).astype(np.uint8))
im = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
ImageDraw.Draw(im).text((5, 5), f'original | final reading, misfit {costs[0]:.0f} | stuck reading, misfit {costs[1]:.0f}', fill=(255, 255, 255))
im.save(out)
print(costs)
