"""Zoomed view of one line split into 3 rows, with source-x ruler.
Usage: python3.11 -I work/zoom_line.py source/dfv73tvrqdic1.jpg LINE OUT.png [x0 x1]"""
import sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFont
src = Image.open(sys.argv[1]).convert('RGB')
src = ImageEnhance.Contrast(src).enhance(1.4)
BANDS = [(372,400),(402,431),(433,462),(465,495),(496,526),(529,558),(561,594),(594,623),
         (625,656),(659,692),(694,728),(728,763),(764,801),(800,839),(836,871),(868,918)]
li = int(sys.argv[2]); y0, y1 = BANDS[li - 1]
X0, X1 = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (70, 715)
S = 5; parts = 3; w = (X1 - X0 + parts - 1) // parts
font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 20)
rows = []
for p in range(parts):
    a = X0 + p * w; b = a + w
    st = src.crop((a, y0, b, y1)).resize((w * S, (y1 - y0) * S), Image.LANCZOS)
    c = Image.new('RGB', (st.width, st.height + 24), 'white'); c.paste(st, (0, 24))
    d = ImageDraw.Draw(c)
    for x in range(a - a % 5, b, 5):
        if x < a: continue
        px = (x - a) * S
        d.line([(px, 14 if x % 10 else 4), (px, 24)], fill='red')
        if x % 10 == 0: d.text((px + 2, 0), str(x), fill='red', font=font)
    rows.append(c)
out = Image.new('RGB', (rows[0].width, sum(r.height for r in rows)), 'white')
y = 0
for r in rows: out.paste(r, (0, y)); y += r.height
out.save(sys.argv[3])
