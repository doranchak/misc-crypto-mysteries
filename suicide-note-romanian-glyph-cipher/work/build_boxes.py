"""Turn work/manual_cuts.txt into work/glyph_boxes.json and check it against work/classes.txt.
Usage: python3 work/build_boxes.py"""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
# y centre of each line at x=80 and x=680 (lines 13-16 slope down to the right)
YC = [(386,386),(418,418),(448,449),(481,482),(512,513),(545,545),(580,579),(610,611),
      (642,644),(677,678),(709,713),(744,749),(779,785),(815,822),(850,857),(890,893)]
def tokens(s):
    out, i = [], 0
    while i < len(s):
        if s[i:i+3] in ('...', '!!!'): out.append(s[i]); i += 3; continue
        if s[i] != ' ': out.append(s[i])
        i += 1
    return out
cls = open(os.path.join(HERE, 'classes.txt'), encoding='utf-8').read().strip('\n').split('\n')
boxes = []
FITS, MOVES = [], []
for raw in open(os.path.join(HERE, 'manual_cuts.txt'), encoding='utf-8'):
    raw = raw.strip()
    if not raw or raw.startswith('#'): continue
    if raw.startswith('fit '):
        _, ln, cl, a, b = raw.split(); FITS.append((int(ln), cl, int(a), int(b))); continue
    if raw.startswith('move '):
        _, ln, k, a, b = raw.split(); MOVES.append((int(ln), int(k), int(a), int(b))); continue
    ln, rest = raw.split(':', 1); ln = int(ln)
    items = rest.split()
    seq = []
    for it in items:
        if it.startswith(']'):
            seq[-1][2] = int(it[1:])
        else:
            c, x = it.rsplit('@', 1)
            if seq and seq[-1][2] is None: seq[-1][2] = int(x)
            seq.append([c, int(x), None])
    want = tokens(cls[ln - 1])
    got = [c for c, _, _ in seq]
    assert got == want, (ln, ''.join(got), ''.join(want))
    yl, yr = YC[ln - 1]
    for k, (c, a, b) in enumerate(seq):
        assert b is not None and b > a, (ln, k, c, a, b)
        yc = yl + (yr - yl) * ((a + b) / 2 - 80) / 600
        boxes.append({'line': ln, 'idx': k, 'cls': c, 'x0': a, 'x1': b, 'y0': round(yc - 15), 'y1': round(yc + 12)})
# apply refits: linear map of a run of touching boxes (matched by its class string) onto a new extent
for ln, cl, a1, b1 in FITS:
    items = [b for b in boxes if b['line'] == ln]
    hit = None
    for i in range(len(items) - len(cl) + 1):
        run = items[i:i + len(cl)]
        if ''.join(b['cls'] for b in run) == cl and all(run[j]['x1'] == run[j + 1]['x0'] for j in range(len(run) - 1)):
            hit = run; break
    assert hit, (ln, cl)
    a0, b0 = hit[0]['x0'], hit[-1]['x1']
    f = lambda x: round(a1 + (x - a0) * (b1 - a1) / (b0 - a0))
    for b in hit: b['x0'], b['x1'] = f(b['x0']), f(b['x1'])
for ln, k, a1, b1 in MOVES:
    b = next(b for b in boxes if b['line'] == ln and b['idx'] == k)
    assert not b['cls'].isalpha(), b
    b['x0'], b['x1'] = a1, b1
# snap shared boundaries (glyph ends where the next starts) to the lowest-ink column within +-4 px
import sys
if '--snap' in sys.argv:
    import numpy as np
    from PIL import Image
    from scipy import ndimage as ndi
    im = np.asarray(Image.open(os.path.join(HERE, '..', 'source', 'dfv73tvrqdic1.jpg')).convert('RGB')).astype(int)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    ink = ((r + g + b) < 330) & ((r - g) < 60)
    hor = ndi.binary_dilation(ndi.binary_opening(ink, structure=np.ones((1, 45))), structure=np.ones((3, 1)))
    clean = ink & ~hor
    for A, B in zip(boxes, boxes[1:]):
        if A['line'] != B['line'] or A['x1'] != B['x0']: continue
        y0, y1 = min(A['y0'], B['y0']) + 4, max(A['y1'], B['y1']) - 2
        lo = max(A['x0'] + 4, A['x1'] - 4); hi = min(B['x1'] - 4, A['x1'] + 4)
        if hi <= lo: continue
        cols = [(int(clean[y0:y1, x].sum()), abs(x - A['x1']), x) for x in range(lo, hi + 1)]
        x = min(cols)[2]
        A['x1'] = B['x0'] = x
json.dump(boxes, open(os.path.join(HERE, 'glyph_boxes.json'), 'w'), indent=0)
print(len(boxes), 'items;', sum(1 for b in boxes if b['cls'].isalpha()), 'glyphs')
