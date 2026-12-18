# Use the column-projection segments (glyphs never touch) as glyph boxes, assign them to 14-px monospace cells,
# cluster identical bitmaps and print each class as ASCII art.
import sys, json, numpy as np
from PIL import Image
from collections import Counter
a = np.array(Image.open(sys.argv[1])) == 0
segs = json.load(open(sys.argv[2]))
classes, bitmaps, lines = {}, [], []
for L in segs:
    y0, y1 = L['y0'], L['y1']
    if y1 - y0 > 14: continue   # the noise band at the bottom
    xs = [s[0] for s in L['segs']]
    origin = 5 if min(xs) <= 6 else 9
    cells = {}
    for (x0, x1) in L['segs']:
        sub = a[y0:y1, x0:x1]
        ys = np.nonzero(sub.any(1))[0]
        sub = sub[ys.min():ys.max()+1]
        key = sub.tobytes() + bytes(sub.shape)
        if key not in classes:
            classes[key] = len(bitmaps); bitmaps.append(sub)
        cx = (x0 + x1) / 2.0
        k = int(round((cx - origin - 5) / 14.0))
        assert k not in cells, (y0, x0, k)
        cells[k] = classes[key]
    out = [cells.get(k) for k in range(max(cells) + 1)]
    lines.append({'y0': y0, 'y1': y1, 'origin': origin, 'cells': out})
cnt = Counter(c for L in lines for c in L['cells'] if c is not None)
print('classes', len(bitmaps), 'glyphs', sum(cnt.values()))
for i, b in enumerate(bitmaps):
    print(f'--- class {i} count {cnt[i]} shape {b.shape}')
    for row in b: print(''.join('#' if v else '.' for v in row))
json.dump({'lines': lines, 'bitmaps': [b.astype(int).tolist() for b in bitmaps]}, open(sys.argv[3], 'w'))
