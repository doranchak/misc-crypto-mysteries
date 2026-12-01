"""Every O should be a circle dark on the LEFT (◐), every G dark on the RIGHT (◑)."""
import json, numpy as np
from PIL import Image
im = np.array(Image.open('../original.jpg').convert('L')).astype(float)
G = json.load(open('glyphs.json'))
res = []
for g in G:
    if g['tok'] not in ('O', 'G'): continue
    x0, y0, x1, y1 = g['box']
    if g['line'] == 'R4': y1 = min(y1, 156)          # keep the swap mark out
    blk = im[y0:y1, x0:x1] < 100
    m = (x1 - x0) // 2
    L, R = blk[:, :m].mean(), blk[:, m:].mean()
    res.append(dict(line=g['line'], i=g['i'], tok=g['tok'], left=round(float(L), 2), right=round(float(R), 2)))
bad = [r for r in res if (r['tok'] == 'O') != (r['left'] > r['right'])]
json.dump(dict(circles=res, mismatches=bad), open('circles.json', 'w'), indent=0)
print(len(res), 'circles,', sum(r['tok'] == 'O' for r in res), 'O /', sum(r['tok'] == 'G' for r in res), 'G; mismatches:', bad)
