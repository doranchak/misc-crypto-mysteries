"""Figure: Reddit thumbnail | thumbnail reconstruction re-rendered | supplied original shrunk to 140x78,
with the regions that differ between the two image versions boxed in red."""
import sys
from PIL import Image, ImageDraw, ImageFont
Z = 6; K = 140 / 1920
t = Image.open('src/image/thumb_1g0c15g.jpg').convert('RGB').resize((140 * Z, 78 * Z), Image.NEAREST)
m = Image.open('img/model_thumb_140x78.png').convert('RGB').resize((140 * Z, 78 * Z), Image.NEAREST)
o = Image.open('src/user-supplied/original_1920x1080.png').convert('RGB').resize((140, 78), Image.LANCZOS).resize((140 * Z, 78 * Z), Image.NEAREST)
try: F = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 26)
except Exception: F = None
W = Image.new('RGB', (140 * Z * 3 + 40, 78 * Z + 46), (255, 255, 255)); d = ImageDraw.Draw(W)
boxes = [(1540, 205, 1630, 320), (450, 495, 540, 610), (625, 495, 715, 610), (55, 630, 240, 750)]
for i, (im, lab) in enumerate([(t, 'A. Reddit thumbnail (first version)'), (m, 'B. thumbnail transcription, re-rendered'),
                               (o, 'C. supplied original (edited version), shrunk')]):
    X = i * (140 * Z + 20); W.paste(im, (X, 40)); d.text((X + 4, 6), lab, fill=(0, 0, 0), font=F)
    for (x0, y0, x1, y1) in boxes:
        d.rectangle([X + x0 * K * Z, 40 + y0 * (78 / 1080) * Z, X + x1 * K * Z, 40 + y1 * (78 / 1080) * Z], outline=(220, 0, 0), width=3)
W.save('img/thumb_validation.png'); print(W.size)
