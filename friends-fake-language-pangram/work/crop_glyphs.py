"""Cut each glyph out of the photo -> img/glyphs/NN_<name>.png (only that glyph's own ink,
neighbouring strokes masked out) plus results/contact_sheet.png.
A connected ink component belongs to the glyph whose box contains the component's centre.
usage: python3.11 -I work/crop_glyphs.py <folder>"""
import sys, json, os
import cv2, numpy as np
from PIL import Image, ImageDraw
root = sys.argv[1]
spec = json.load(open(os.path.join(root, 'work/glyphs.json')))
gray = cv2.imread(os.path.join(root, spec['image']), cv2.IMREAD_GRAYSCALE)
bw = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 51, 25)
bw = cv2.morphologyEx(bw, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
n, lab, st, cen = cv2.connectedComponentsWithStats(bw, 8)
out = os.path.join(root, 'img/glyphs'); os.makedirs(out, exist_ok=True)
names = {'||': 'pause', '>': 'play', '.': 'stop'}
tiles = []
for i, g in enumerate(spec['glyphs']):
    x0, y0, x1, y1 = g['box']
    ids = [k for k in range(1, n) if st[k][4] >= 40 and x0 <= cen[k][0] <= x1 and y0 <= cen[k][1] <= y1]
    mask = np.isin(lab, ids).astype(np.uint8) * 255
    mask = cv2.dilate(mask, np.ones((5, 5), np.uint8))          # keep the soft stroke edge
    ff = mask.copy(); h, w = ff.shape                            # fill holes (threshold leaves
    cv2.floodFill(ff, np.zeros((h + 2, w + 2), np.uint8), (0, 0), 255)   # specks in thick ink);
    mask = mask | (255 - ff)                                     # paper inside rings stays light anyway
    ys, xs = np.nonzero(mask); p = 4
    X0, X1, Y0, Y1 = xs.min() - p, xs.max() + p + 1, ys.min() - p, ys.max() + p + 1
    g['tight'] = [int(X0), int(Y0), int(X1), int(Y1)]; g['components'] = len(ids)
    crop = gray[Y0:Y1, X0:X1].astype(float); m = mask[Y0:Y1, X0:X1] > 0
    paper = np.percentile(gray[Y0:Y1, X0:X1][~m], 60) if (~m).any() else 220
    ink = np.clip((crop - 20) / max(paper - 40, 1), 0, 1)        # 0 = ink, 1 = paper
    others = [k for k in range(1, n) if k not in ids and st[k][4] >= 40]
    om = cv2.dilate(np.isin(lab, others).astype(np.uint8), np.ones((7, 7), np.uint8))[Y0:Y1, X0:X1] > 0
    ink[om & ~m] = 1.0                                           # blank out neighbouring glyphs only
    rgba = np.zeros(crop.shape + (4,), np.uint8); rgba[..., :3] = 20
    rgba[..., 3] = ((1 - ink) * 255).astype(np.uint8)            # transparent background
    nm = names.get(g['letter'], g['letter'] if g['letter'].islower() else g['letter'] + 'cap')
    fn = '%02d_%s.png' % (i, nm)
    Image.fromarray(rgba, 'RGBA').save(os.path.join(out, fn)); g['file'] = 'img/glyphs/' + fn
    tiles.append((g['letter'], Image.fromarray(rgba, 'RGBA')))
json.dump(spec, open(os.path.join(root, 'results/glyphs_with_files.json'), 'w'), indent=1)
W, H, cols = 110, 150, 10; rows = (len(tiles) + cols - 1) // cols
sheet = Image.new('RGBA', (cols * W, rows * H), (255, 255, 255, 255)); d = ImageDraw.Draw(sheet)
for k, (L, c) in enumerate(tiles):
    s = min(90 / c.width, 110 / c.height, 1.5); cc = c.resize((int(c.width * s), int(c.height * s)))
    x = (k % cols) * W; y = (k // cols) * H
    sheet.alpha_composite(cc, (x + (W - cc.width) // 2, y + 5)); d.text((x + W // 2 - 4, y + 125), L, fill=(0, 0, 0, 255))
sheet.convert('RGB').save(os.path.join(root, 'results/contact_sheet.png'))
print(len(tiles), 'glyph crops;', 'components per glyph:', [g['components'] for g in spec['glyphs']])
