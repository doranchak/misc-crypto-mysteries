# Render Gardiner V-series rope signs (and the 13 wall signs) from macOS Noto Sans Egyptian Hieroglyphs
# for visual comparison with the wall.  Output: img/noto-v-series.png, work/noto_wall_signs.png
import unicodedata
from PIL import Image, ImageDraw, ImageFont
F = '/System/Library/Fonts/Supplemental/NotoSansEgyptianHieroglyphs-Regular.ttf'
font = ImageFont.truetype(F, 64)
small = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 14)

def sheet(names, out, cols=8, W=110, H=120):
    im = Image.new('L', (cols * W, ((len(names) + cols - 1) // cols) * H), 255)
    d = ImageDraw.Draw(im)
    for i, n in enumerate(names):
        c = unicodedata.lookup('EGYPTIAN HIEROGLYPH ' + n)
        x, y = (i % cols) * W, (i // cols) * H
        d.text((x + 15, y + 5), c, font=font, fill=0)
        d.text((x + 5, y + H - 22), f'{n} {ord(c):X}', font=small, fill=0)
    im.save(out)

sheet(['V001', 'V002', 'V004', 'V006', 'V007', 'V009', 'V010', 'V011', 'V012', 'V013', 'V014', 'V015', 'V016', 'V017',
       'V018', 'V019', 'V022', 'V024', 'V025', 'V026', 'V028', 'V033', 'O034', 'S034'], 'img/noto-v-series.png')
sheet(['M017', 'V031', 'S029', 'G017', 'G001', 'V004', 'G043', 'X001', 'E023', 'Q003', 'N029', 'N035', 'O004'],
      'work/noto_wall_signs.png', cols=7)
