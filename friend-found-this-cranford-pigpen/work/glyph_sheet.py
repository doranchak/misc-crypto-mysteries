# Contact sheet of every glyph, enlarged 6x with auto-contrast, labelled with its reading.
# usage: python3.11 -I glyph_sheet.py <photo> <out.png> <work dir>
import sys
from PIL import Image, ImageOps, ImageDraw
sys.path.insert(0, sys.argv[3])
from glyph_boxes import BOXES
READ = {'L1-01':'E','L1-02':'D','L1-03':'N','L1-04':'A','L1-05':'-','L1-06':'N','L1-07':'I','L1-08':'L','L1-09':'L','L1-10':'R',
        'L2-01':'D','L2-02':'R','L2-03':'E','L2-04':'X','L2-05':'E','L2-06':'L','L2-07':'.','L2-08':'M','L2-09':'O'}
im = Image.open(sys.argv[1]).convert('L')
S = 5; tiles = []
for k, b in BOXES.items():
    c = ImageOps.autocontrast(im.crop(b), cutoff=2)
    c = c.resize((c.width*S, c.height*S), Image.LANCZOS)
    t = Image.new('L', (max(c.width, 90), c.height+22), 255); t.paste(c, (0, 22))
    ImageDraw.Draw(t).text((4, 5), '%s = %s' % (k, READ[k]), fill=0)
    tiles.append(t)
W = 1240; x = y = rowh = 0; pos = []
for t in tiles:
    if x + t.width > W: x = 0; y += rowh + 8; rowh = 0
    pos.append((x, y)); x += t.width + 8; rowh = max(rowh, t.height)
sheet = Image.new('L', (W, y + rowh), 255)
for t, p in zip(tiles, pos): sheet.paste(t, p)
sheet.save(sys.argv[2], optimize=True)
