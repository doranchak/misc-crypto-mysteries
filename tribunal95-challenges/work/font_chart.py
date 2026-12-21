import sys, unicodedata
from PIL import Image, ImageDraw, ImageFont
font, start, end, out = sys.argv[1], int(sys.argv[2], 16), int(sys.argv[3], 16), sys.argv[4]
f = ImageFont.truetype(font, 44)
fs = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Unicode.ttf', 12)
chars = [chr(c) for c in range(start, end+1)]
cols = 10
im = Image.new('RGB', (cols*120, ((len(chars)+cols-1)//cols)*90), 'white'); d = ImageDraw.Draw(im)
for i, ch in enumerate(chars):
    x = (i % cols)*120; y = (i//cols)*90
    d.text((x+30, y+2), ch, font=f, fill='black')
    nm = unicodedata.name(ch, hex(ord(ch))).split(' LETTER ')[-1]
    d.text((x+5, y+68), nm[:20], font=fs, fill='blue')
im.save(out)
