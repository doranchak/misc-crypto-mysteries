import sys
sys.path.insert(0, sys.argv[1])
from glyphs import G, ROWS
from PIL import Image, ImageDraw, ImageFont
im = Image.open(sys.argv[2]).convert('RGB')
d = ImageDraw.Draw(im)
f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 13)
for ln, w, c, x0, x1 in G:
    y0, y1 = ROWS[ln]
    col = [(230,40,40),(30,120,230),(20,160,60)][ln-1]
    d.rectangle([x0, y0, x1, y1], outline=col, width=1)
    d.text(((x0+x1)/2-4, y1-2 if ln==3 else y0-14), c, fill=col, font=f)
im.crop((200, 260, 960, 450)).resize((1520, 380)).save(sys.argv[3])
