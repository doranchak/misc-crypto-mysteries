"""Segment glyphs in the real photo (images/photo2.png): ink mask, line tracking, per-line boxes.
Writes results2/boxes2.json {line: [[x0,y0,x1,y1,px],...]} with lines named B1..B12, K1..K11."""
import json, os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
im = np.array(Image.open(HERE + '/images/photo2.png').convert('RGB')).astype(int)
R, G, B = im[..., 0], im[..., 1], im[..., 2]
gray = im.mean(2)
blue = (B - R > 38) & (R < 170) & (B > 80)
black = (gray < 100) & (np.abs(B - R) < 45)
ink = blue | black
ink[:, :40] = False
ink = ndi.binary_opening(ink, structure=np.ones((2, 2)))
lab, n = ndi.label(ink, structure=np.ones((3, 3)))
objs = ndi.find_objects(lab); sizes = ndi.sum(ink, lab, range(1, n + 1))
comps = []
for k, sl in enumerate(objs):
    if sizes[k] < 30: continue
    y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
    comps.append([x0, y0, x1, y1, int(sizes[k]), bool(blue[sl][lab[sl] == k + 1].mean() > 0.5)])
big = sorted([c for c in comps if c[3] - c[1] >= 22], key=lambda c: c[0])
lines = []  # each: list of comps
for c in big:
    cy = (c[1] + c[3]) / 2; best = None
    for L in lines:
        tail = L[-6:]; xs = np.array([(t[0] + t[2]) / 2 for t in tail]); ys = np.array([(t[1] + t[3]) / 2 for t in tail])
        if (c[0] - L[-1][2]) > 260: continue
        pred = ys.mean() if len(tail) < 3 else np.polyval(np.polyfit(xs, ys, 1), (c[0] + c[2]) / 2)
        d = abs(cy - pred)
        if d < 38 and (best is None or d < best[0]): best = (d, L)
    if best: best[1].append(c)
    else: lines.append([c])
lines = [L for L in lines if len(L) >= 4]
lines.sort(key=lambda L: np.median([(c[1] + c[3]) / 2 for c in L]))
merged = True
while merged:  # merge fragments of one text line (line pitch is ~103 px)
    merged = False
    for i in range(len(lines) - 1):
        a = np.median([(c[1] + c[3]) / 2 for c in lines[i]]); b = np.median([(c[1] + c[3]) / 2 for c in lines[i + 1]])
        if b - a < 50:
            lines[i] = sorted(lines[i] + lines[i + 1], key=lambda c: c[0]); del lines[i + 1]; merged = True; break
# attach small comps (dots etc.) to nearest line by vertical distance at that x
for c in comps:
    if c[3] - c[1] >= 22: continue
    cx, cy = (c[0] + c[2]) / 2, (c[1] + c[3]) / 2; best = None
    for L in lines:
        xs = np.array([(t[0] + t[2]) / 2 for t in L]); ys = np.array([(t[1] + t[3]) / 2 for t in L])
        if cx < L[0][0] - 60 or cx > L[-1][2] + 60: continue
        j = np.argsort(np.abs(xs - cx))[:4]; d = abs(cy - ys[j].mean())
        if d < 45 and (best is None or d < best[0]): best = (d, L)
    if best: best[1].append(c)
names = ['B%d' % i for i in range(1, 13)] + ['K%d' % i for i in range(1, 12)]
print('lines found', len(lines))
for L in lines: print('  y~%d x %d-%d n=%d' % (np.median([(c[1]+c[3])/2 for c in L]), min(c[0] for c in L), max(c[2] for c in L), len(L)))
out = {}
for name, L in zip(names, lines):
    cs = sorted(L, key=lambda c: c[0]); gl = []
    for c in cs:
        if gl and c[0] <= gl[-1][2] + 3 and not (c[3] - c[1] >= 22 and gl[-1][3] - gl[-1][1] >= 22 and c[0] > gl[-1][2] - 2):
            g = gl[-1]; g[0] = min(g[0], c[0]); g[1] = min(g[1], c[1]); g[2] = max(g[2], c[2]); g[3] = max(g[3], c[3]); g[4] += c[4]
        else: gl.append(c[:5])
    out[name] = gl
json.dump(out, open(HERE + '/results2/boxes2.json', 'w'))
print({k: len(v) for k, v in out.items()}, sum(len(v) for v in out.values()))
