"""Every O should be a circle dark on the LEFT (◐), every G dark on the RIGHT (◑).
Measures the darker half of each O/G glyph box on all three pages -> circles.json."""
import json, numpy as np, cv2
from PIL import Image
res = []
for P in '123':
    im = np.array(Image.open(f'../page{P}.png').convert('L')).astype(float)
    for g in json.load(open(f'p{P}_glyphs.json')):
        if g['tok'] not in ('O', 'G'): continue
        x0, y0, x1, y1 = g['box']
        if (P, g['line']) == ('1', 'R4'): y1 = min(y1, 270)        # keep page 1's swap mark out
        blk = (im[y0:y1, x0:x1] < 100).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(blk, 8)          # the circle = biggest blob
        k = max(range(1, n), key=lambda j: st[j, 4])
        bx, by, bw, bh, _ = st[k]
        disc = blk[by:by + bh, bx:bx + bw]
        m = bw // 2
        L, R = disc[:, :m].mean(), disc[:, m:].mean()
        side = 'left' if L - R > 0.08 else 'right' if R - L > 0.08 else 'filled'
        res.append(dict(page=int(P), line=g['line'], i=g['i'], tok=g['tok'], left=round(float(L), 2), right=round(float(R), 2), dark=side))
# looked at by eye: O-shaped circles whose measurement is thrown by heavy fill-in or a joining stroke
REVIEWED = {(2, 'T4', 5), (2, 'T8', 13), (3, 'T2', 1)}
bad = [r for r in res if (r['tok'], r['dark']) in (('O', 'right'), ('G', 'left')) and (r['page'], r['line'], r['i']) not in REVIEWED]
import collections
print(collections.Counter((r['tok'], r['dark']) for r in res))
json.dump(dict(circles=res, mismatches=bad, reviewed=sorted(REVIEWED)), open('circles.json', 'w'), indent=0)
print(len(res), 'circles,', sum(r['tok'] == 'O' for r in res), 'O /', sum(r['tok'] == 'G' for r in res), 'G; mismatches:')
for b in bad: print(' ', b)
