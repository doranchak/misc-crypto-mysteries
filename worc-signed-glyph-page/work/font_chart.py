"""Render a Unicode block from a font as a labelled chart for visual comparison with the hand-drawn glyphs."""
import sys, unicodedata
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
path, start, end, out = sys.argv[1], int(sys.argv[2], 16), int(sys.argv[3], 16), sys.argv[4]
cmap = TTFont(path).getBestCmap()
cps = [c for c in range(start, end + 1) if c in cmap]
f = ImageFont.truetype(path, 64); small = ImageFont.load_default()
cols = 12; W, H = 150, 120
rows = (len(cps) + cols - 1) // cols
im = Image.new('RGB', (cols * W, rows * H), 'white'); d = ImageDraw.Draw(im)
for i, c in enumerate(cps):
    x, y = (i % cols) * W, (i // cols) * H
    d.text((x + 40, y + 5), chr(c), font=f, fill='black')
    name = unicodedata.name(chr(c), hex(c)).replace('LINEAR B SYLLABLE ', '').replace('CYPRIOT SYLLABLE ', '').replace('LINEAR B SYMBOL ', 'sym ').replace('LINEAR B IDEOGRAM ', 'id ')
    d.text((x + 4, y + 100), name[:24], font=small, fill='red')
im.save(out)
print(len(cps))
