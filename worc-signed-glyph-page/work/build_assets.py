"""Build report images: glyph sprite sheet (+ JSON index), annotated page, downscaled page."""
import sys, json
sys.path.insert(0, 'work')
from key import KEY
from PIL import Image, ImageDraw, ImageFont
im = Image.open('src/images/5afxvzbypd0c1.jpg').convert('RGB')
B = json.load(open('results/glyph_boxes.json'))
H = 72; PAD = 8; COLS = 20
crops = []
for L in B:
    for i, (b, code) in enumerate(zip(L['boxes'], L['codes'])):
        x0, y0, x1, y1 = b
        cr = im.crop((x0 - PAD, y0 - PAD, x1 + PAD, y1 + PAD))
        s = H / cr.height
        w = max(20, min(150, round(cr.width * s)))
        crops.append((L['line'], i, code, cr.resize((w, H), Image.LANCZOS)))
cellw = 150
rows = (len(crops) + COLS - 1) // COLS
sheet = Image.new('RGB', (COLS * cellw, rows * H), 'white')
index = []
for k, (ln, i, code, c) in enumerate(crops):
    x, y = (k % COLS) * cellw, (k // COLS) * H
    sheet.paste(c, (x, y))
    index.append({'line': ln, 'i': i, 'code': code, 'x': x, 'y': y, 'w': c.width, 'h': H})
sheet.save('img/glyph_sprite.jpg', quality=82)
json.dump({'w': sheet.width, 'h': sheet.height, 'glyphs': index}, open('results/glyph_sprite.json', 'w'))
# annotated page: each handwritten line followed by a white band with the plaintext under each glyph
try:
    f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 44)
except OSError:
    f = ImageFont.load_default()
centers = [530, 665, 790, 915, 1040, 1160, 1278, 1395, 1515, 1640, 1772, 1895]
X0, X1, BAND = 290, 3800, 58
ann = Image.new('RGB', (X1 - X0, 12 * (150 + BAND)), 'white')
for li, L in enumerate(B):
    c = centers[li]; y = li * (150 + BAND)
    ann.paste(im.crop((X0, c - 75, X1, c + 75)), (0, y))
    d = ImageDraw.Draw(ann)
    for b, code in zip(L['boxes'], L['codes']):
        x0, y0, x1, y1 = b; p = KEY[code]; xm = (x0 + x1) / 2 - X0
        if p == ' ':
            d.ellipse([xm - 7, y + 150 + BAND / 2 - 7, xm + 7, y + 150 + BAND / 2 + 7], fill=(0, 110, 200))
        else:
            tw = d.textlength(p, font=f)
            d.text((xm - tw / 2, y + 150 + 4), p, fill=(200, 0, 0), font=f)
ann.resize((ann.width * 45 // 100, ann.height * 45 // 100), Image.LANCZOS).save('img/page_annotated.jpg', quality=80)
pg = im.resize((1600, 1200), Image.LANCZOS); pg.save('img/page_1600.jpg', quality=80)
# detail crop of the text block at higher resolution for the transcription section
tb = im.crop((290, 420, 3800, 1990)); tb.resize((tb.width // 2, tb.height // 2), Image.LANCZOS).save('img/text_block.jpg', quality=82)
print(len(crops), sheet.size)
