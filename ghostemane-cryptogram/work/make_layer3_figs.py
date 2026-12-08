"""Figures and measurements for the third-layer checks:
images/blood-marks.jpg  - the 24 blood-marked cells, zoomed, with column/row/letter
images/oversized-m.jpg  - symbol 15 at row 9, column 6 next to a normal copy
results/layer3_drops.json - per mark: number of red drops, their areas, centre offset (cell units)
results/layer3_glyph_sizes.json - cells whose ink area differs >35% from their symbol's median
Run with /opt/homebrew/bin/python3.11 (numpy + cv2)."""
import json
from pathlib import Path
import numpy as np, cv2
D = Path(__file__).resolve().parent.parent
im = cv2.imread(str(D / 'images/ghostemane-cipher-1133.jpg'))
X0, Y0, P = 55.7, 41.4, 41.15
G = [[int(x) for x in l.split()] for l in (D / 'transcription_numbers.txt').read_text().split('\n') if l.strip()]
f = im.astype(int); B, Gc, R = f[..., 0], f[..., 1], f[..., 2]
red = ((R > 140) & (R - Gc > 50) & (R - B > 40)).astype(np.uint8)
n, lab, st, cen = cv2.connectedComponentsWithStats(red, 8)
rows = [b['row'] for b in sorted((b for b in json.loads((D / 'results/red_marks.json').read_text())['blobs']), key=lambda b: (b['col'], -b['area']))]
marks = {}
for b in json.loads((D / 'results/red_marks.json').read_text())['blobs']:
    if b['col'] not in marks or b['area'] > marks[b['col']]['area']: marks[b['col']] = b
feat, tiles = [], []
for col in range(1, 25):
    r = marks[col]['row']; c = col - 1
    cx = X0 + (c + .5) * P; cy = Y0 + (r - .5) * P
    comps = [i for i in range(1, n) if st[i, 4] >= 6 and int((cen[i][0] - X0) // P) == c and int((cen[i][1] - Y0) // P) == r - 1]
    area = sum(int(st[i, 4]) for i in comps)
    mx = sum(cen[i][0] * st[i, 4] for i in comps) / area; my = sum(cen[i][1] * st[i, 4] for i in comps) / area
    feat.append({'col': col, 'row': r, 'letter': chr(64 + r), 'symbol': G[r - 1][c], 'drops': len(comps),
                 'areas': sorted((int(st[i, 4]) for i in comps), reverse=True), 'dx': round((mx - cx) / P, 2), 'dy': round((my - cy) / P, 2)})
    t = im[int(cy - P * .75):int(cy + P * .75), int(cx - P * .75):int(cx + P * .75)]
    t = cv2.resize(t, (140, 140), interpolation=cv2.INTER_CUBIC)
    t = cv2.copyMakeBorder(t, 18, 2, 2, 2, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    cv2.putText(t, f'col {col}: row {r} = {chr(64 + r)}', (3, 13), cv2.FONT_HERSHEY_SIMPLEX, .4, (0, 0, 0), 1)
    tiles.append(t)
cv2.imwrite(str(D / 'images/blood-marks.jpg'), np.vstack([np.hstack(tiles[i:i + 8]) for i in range(0, 24, 8)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
(D / 'results/layer3_drops.json').write_text(json.dumps(feat, indent=0))
# glyph size check (ink = dark pixels, red excluded)
g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); ink = (g < 150) & (red == 0)
area = {}
for r in range(25):
    for c in range(25):
        x = int(round(X0 + c * P)); y = int(round(Y0 + r * P)); area[(r, c)] = int(ink[y + 1:y + 40, x + 1:x + 40].sum())
by = {}
for (r, c), a in area.items(): by.setdefault(G[r][c], []).append(((r, c), a))
odd = []
for s, l in by.items():
    if len(l) < 3: continue
    med = float(np.median([a for _, a in l]))
    odd += [{'symbol': s, 'row': r + 1, 'col': c + 1, 'ratio': round(a / med, 2)} for (r, c), a in l if a / med > 1.35 or a / med < .65]
(D / 'results/layer3_glyph_sizes.json').write_text(json.dumps({'rule': 'ink area (gray<150, red excluded) vs median of the same symbol; flagged if >1.35x or <0.65x', 'flagged': odd}, indent=0))
print('flagged', odd)
# oversized M figure
def cell(r, c, pad=6):
    x = int(round(X0 + c * P)) - pad; y = int(round(Y0 + r * P)) - pad
    return cv2.resize(im[y:y + 41 + 2 * pad, x:x + 41 + 2 * pad], (212, 212), interpolation=cv2.INTER_CUBIC)
a, b = cell(8, 5), cell(6, 11)
fig = np.hstack([cv2.copyMakeBorder(a, 20, 2, 2, 8, cv2.BORDER_CONSTANT, value=(255, 255, 255)), cv2.copyMakeBorder(b, 20, 2, 8, 2, cv2.BORDER_CONSTANT, value=(255, 255, 255))])
cv2.putText(fig, 'row 9, col 6 (oversized)', (6, 14), cv2.FONT_HERSHEY_SIMPLEX, .42, (0, 0, 0), 1)
cv2.putText(fig, 'row 7, col 12 (normal)', (232, 14), cv2.FONT_HERSHEY_SIMPLEX, .42, (0, 0, 0), 1)
cv2.imwrite(str(D / 'images/oversized-m.jpg'), fig, [cv2.IMWRITE_JPEG_QUALITY, 90])
