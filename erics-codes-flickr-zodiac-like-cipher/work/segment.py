"""Segment the 24x13 glyph grid: per row band, find connected ink blobs, separate dots, assign glyphs to 13 columns.
Writes a contact sheet per row with each cell numbered, plus a JSON of cell boxes."""
import sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
src, outdir = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB')
a = np.asarray(im).astype(int)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
ink = ((r - g > 55) & (r > 110) & (r - b > 10)) | ((r - g > 40) & (b - g > 20) & (r < 200))
bands = [(110, 176), (218, 282), (322, 390), (426, 490), (525, 584), (633, 696), (737, 802), (837, 899), (939, 1001), (1022, 1120), (1136, 1214), (1237, 1313), (1347, 1412), (1456, 1520), (1551, 1622), (1658, 1729), (1760, 1826), (1866, 1934), (1963, 2042), (2064, 2137), (2165, 2237), (2269, 2348), (2374, 2447), (2472, 2566)]
# column centres from global vertical projection
colp = ink[100:2580].sum(0).astype(float)
colp = np.convolve(colp, np.ones(41) / 41, 'same')
peaks = []
for x in range(30, len(colp) - 30):
    if colp[x] == colp[x - 30:x + 31].max() and colp[x] > 50:
        if not peaks or x - peaks[-1] > 60: peaks.append(x)
print('column peaks', len(peaks), peaks)
json.dump({'bands': bands, 'cols': peaks}, open(outdir + '/grid.json', 'w'))
