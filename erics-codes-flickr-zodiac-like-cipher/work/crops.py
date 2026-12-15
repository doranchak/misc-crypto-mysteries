"""Cut the page into row strips (3 rows per image) with row labels, for transcription checking."""
import sys
from PIL import Image, ImageDraw, ImageFont
src, outdir = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB')
bands = [(110, 176), (218, 282), (322, 390), (426, 490), (525, 584), (633, 696), (737, 802), (837, 899), (939, 1001), (1022, 1120), (1136, 1214), (1237, 1313), (1347, 1412), (1456, 1520), (1551, 1622), (1658, 1729), (1760, 1826), (1866, 1934), (1963, 2042), (2064, 2137), (2165, 2237), (2269, 2348), (2374, 2447)]
f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 28)
for k in range(0, 23, 3):
    grp = bands[k:k+3]
    y0 = grp[0][0] - 25; y1 = grp[-1][1] + 25
    c = im.crop((120, y0, 1700, y1))
    d = ImageDraw.Draw(c)
    for j, (a, b) in enumerate(grp):
        d.text((2, (a + b) // 2 - y0 - 14), 'R%d' % (k + j + 1), fill=(0, 120, 0), font=f)
    d.text((1500, 2), 'TOP', fill=(0, 0, 255), font=f)
    c.save('%s/rows_%02d.png' % (outdir, k + 1))
