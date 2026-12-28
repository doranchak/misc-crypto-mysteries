"""Apply transcription2.txt to results2/boxes2.json -> results2/glyphs2.json"""
import json, os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
boxes = json.load(open(HERE + '/results2/boxes2.json'))
im = np.array(Image.open(HERE + '/images/photo2.png').convert('RGB')).astype(int)
R, G, B = im[..., 0], im[..., 1], im[..., 2]; gray = im.mean(2)
ink = ((B - R > 38) & (R < 170) & (B > 80)) | ((gray < 100) & (np.abs(B - R) < 45))
def bbox_of(mask, x0, y0):
    ys = np.where(mask.any(1))[0]; xs = np.where(mask.any(0))[0]
    return [int(x0 + xs[0]), int(y0 + ys[0]), int(x0 + xs[-1] + 1), int(y0 + ys[-1] + 1)]
def split(g, k):
    x0, y0, x1, y1 = g[:4]; col = ink[y0:y1, x0:x1].sum(0); runs = []; i = 0
    while i < len(col):
        if col[i] == 0:
            j = i
            while j < len(col) and col[j] == 0: j += 1
            runs.append((j - i, (i + j) // 2)); i = j
        else: i += 1
    cuts = sorted(c for _, c in sorted(runs, reverse=True)[:k - 1])
    if len(cuts) < k - 1:
        cuts = []
        for m in range(1, k):
            t = int(len(col) * m / k); w = max(3, len(col) // (3 * k)); seg = col[max(0, t - w):t + w]
            cuts.append(max(0, t - w) + int(np.argmin(seg)))
    edges = [0] + cuts + [x1 - x0]; out = []
    for a, b in zip(edges[:-1], edges[1:]):
        sub = ink[y0:y1, x0 + a:x0 + b]
        out.append(bbox_of(sub, x0 + a, y0) if sub.any() else [x0 + a, y0, x0 + b, y1])
    return out
def recover(prev, nxt, yc):
    x0 = prev[2] + 2 if prev else (nxt[0] - 80); x1 = nxt[0] - 2 if nxt else prev[2] + 80
    y0, y1 = int(yc - 40), int(yc + 40)
    sub = ink[y0:y1, x0:x1]
    lab, n = ndi.label(sub, structure=np.ones((3, 3)))
    if n == 0: return [x0, int(yc - 10), x1, int(yc + 10)], False
    sz = ndi.sum(sub, lab, range(1, n + 1)); keep = np.isin(lab, 1 + np.where(sz >= 12)[0])
    if not keep.any(): return [x0, int(yc - 10), x1, int(yc + 10)], False
    return bbox_of(keep, x0, y0), True
result = {}; missing = []
for L in open(HERE + '/work2/transcription2.txt'):
    L = L.strip()
    if not L or L.startswith('#'): continue
    name, toks = L.split(':', 1); toks = toks.split(); bl = boxes[name]; i = 0; glyphs = []
    yc = float(np.median([(b[1] + b[3]) / 2 for b in bl]))
    pend = []
    for t in toks:
        if t.endswith('!'): glyphs.append((t[:-1], None)); continue
        if '*' in t:
            lab, k = t.split('*'); k = int(k); gs = bl[i:i + k]; i += k
            glyphs.append((lab, [min(g[0] for g in gs), min(g[1] for g in gs), max(g[2] for g in gs), max(g[3] for g in gs)]))
        elif '+' in t:
            labs = t.split('+'); parts = split(bl[i], len(labs)); i += 1
            for lab, p in zip(labs, parts): glyphs.append((lab, p))
        else:
            glyphs.append((t, bl[i][:4])); i += 1
    if i != len(bl): print('BOX MISMATCH', name, i, len(bl))
    for j, (lab, b) in enumerate(glyphs):
        if b is None:
            prev = next((glyphs[q][1] for q in range(j - 1, -1, -1) if glyphs[q][1] is not None), None)
            nxt = next((glyphs[q][1] for q in range(j + 1, len(glyphs)) if glyphs[q][1] is not None), None)
            nb, ok = recover(prev, nxt, yc); glyphs[j] = (lab, nb); missing.append((name, j + 1, lab, ok))
    result[name] = [(l, [int(v) for v in b]) for l, b in glyphs]
json.dump(result, open(HERE + '/results2/glyphs2.json', 'w'))
from collections import Counter
allt = [g[0] for v in result.values() for g in v]; c = Counter(allt)
print('recovered', missing)
print('tokens', len(allt), 'types', len(c), 'blue', sum(len(v) for k, v in result.items() if k[0] == 'B'))
print(c.most_common())
