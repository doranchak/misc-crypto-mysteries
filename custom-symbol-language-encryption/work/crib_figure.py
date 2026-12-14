"""Enhance the faint show-through from the sheet underneath (a glyph line + 'Hello my name is ...') and label the
glyphs that can be made out with the key.  The name after 'is' is deliberately cropped away.
Usage: python3.11 -I crib_figure.py IMG OUTPNG"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
im = Image.open(sys.argv[1])
a = np.asarray(im).astype(float)
def enhance(y0, y1, x0, x1, gain=22, sig=1.8):
    x = a[y0:y1, x0:x1]
    raw = np.mean([ndimage.median_filter(x[:, :, c], size=(45, 45)) - x[:, :, c] for c in range(3)], axis=0)
    front = ndimage.binary_dilation(raw > 30, iterations=3)
    d = ndimage.gaussian_filter(np.where(front, 0, raw), sig)
    d = d - ndimage.median_filter(d, size=(1, 151))
    return Image.fromarray(255 - np.clip(d * gain + 10, 0, 255).astype(np.uint8)).convert('RGB')
X0 = 250
top = enhance(1800, 1950, X0, 2230)
bot = enhance(2120, 2240, X0, 1215, gain=16)
labels = [(315, 410, 'Z h'), (455, 480, '∷ e'), (540, 615, '@ l'), (665, 700, '· o?'), (775, 820, 'G ␣'), (870, 1080, 'H m'),
          (1110, 1150, 'x ī'), (1200, 1240, 'G ␣'), (1280, 1440, 'R n'), (1495, 1555, '∀ ā'), (1600, 1780, 'H m'),
          (1840, 1890, 'G ␣'), (1955, 2015, '∴ i'), (2040, 2080, '— z'), (2170, 2215, 'G ␣')]
W = top.width; H = top.height + bot.height + 70
out = Image.new('RGB', (W, H), 'white'); out.paste(top, (0, 34)); out.paste(bot, (0, 34 + top.height + 30))
dr = ImageDraw.Draw(out)
f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Unicode.ttf', 22)
for x0, x1, t in labels:
    cx = (x0 + x1) // 2 - X0
    dr.text((cx - 18, 4), t, fill=(200, 0, 0), font=f)
    dr.line((x0 - X0, 32, x1 - X0, 32), fill=(200, 0, 0), width=2)
dr.text((6, 34 + top.height + 4), 'same sheet, two ruled lines lower (plain handwriting; the name after "is" is cropped off):', fill=(0, 0, 160), font=f)
out = out.resize((W * 3 // 4, H * 3 // 4), Image.LANCZOS)
out.save(sys.argv[2])
print(out.size)
