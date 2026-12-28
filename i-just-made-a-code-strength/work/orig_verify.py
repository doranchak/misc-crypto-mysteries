"""Re-render the extracted transcription (orig_items.json) at 1920x1080 and compare with the original ink mask.
Writes a diff image (red = ink not explained, blue = rendered but no ink) and prints counts."""
import sys, json, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
a = np.array(Image.open(sys.argv[1]).convert('L')) < 110
D = json.load(open(sys.argv[2])); S = D['S']
SEG = {'T': ((0, 0), (1, 0)), 'B': ((0, 1), (1, 1)), 'L': ((0, 0), (0, 1)), 'R': ((1, 0), (1, 1)),
       'M': ((0, .5), (1, .5)), 'C': ((.5, 0), (.5, 1)), 'D': ((0, 0), (1, 1)), 'U': ((0, 1), (1, 0))}
im = Image.new('L', (1920, 1080), 0); dr = ImageDraw.Draw(im)
for li, items in D['lines'].items():
    for d in items:
        if d['kind'] == 'glyph':
            X, Y = d['x'], d['Y']
            for st in d['name']:
                (x0, y0), (x1, y1) = SEG[st]
                dr.line([(X + x0 * S, Y + y0 * S), (X + x1 * S, Y + y1 * S)], fill=255, width=6)
        else:
            dr.rectangle([d['x0'], d['y0'], d['x1'] - 1, d['y1'] - 1], fill=255)
r = np.array(im) > 0
r2 = ndimage.binary_dilation(r, iterations=4)
miss = a & ~r2
extra = r & ~ndimage.binary_dilation(a, iterations=4)
lab, n = ndimage.label(miss); sizes = ndimage.sum(miss, lab, range(1, n + 1))
lab2, n2 = ndimage.label(extra); sizes2 = ndimage.sum(extra, lab2, range(1, n2 + 1))
print('unexplained ink blobs >20px:', int((sizes > 20).sum()), 'max', int(sizes.max()) if n else 0)
print('rendered-without-ink blobs >20px:', int((sizes2 > 20).sum()), 'max', int(sizes2.max()) if n2 else 0)
out = np.full((1080, 1920, 3), 255, np.uint8); out[a] = (170, 170, 170); out[miss] = (220, 0, 0); out[extra] = (0, 0, 220)
Image.fromarray(out).save(sys.argv[3])
