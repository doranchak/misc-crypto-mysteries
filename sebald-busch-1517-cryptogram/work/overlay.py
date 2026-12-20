"""Draw glyph boxes + decrypted letters on the cryptogram crop.
python3.11 -I work/overlay.py  -> results/overlay.png, results/glyph_sheet.png"""
import json, os
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, 'results', 'glyphs.json')))
im = Image.open(os.path.join(ROOT, 'src', '00000807.jpg')).convert('RGB')
X0, Y0, X1, Y1 = 330, 560, 2470, 960
crop = im.crop((X0, Y0, X1, Y1))
try:
    font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 26)
    small = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 16)
except Exception:
    font = small = ImageFont.load_default()
ov = crop.copy(); dr = ImageDraw.Draw(ov)
for i, g in enumerate(d['glyphs']):
    x0, y0, x1, y1 = g['box']
    col = (200, 0, 0) if g['label'] in ('6', 'R') else (0, 90, 200)
    dr.rectangle([x0 - X0, y0 - Y0, x1 - X0, y1 - Y0], outline=col, width=2)
    dr.text(((x0 + x1) / 2 - X0 - 8, y1 - Y0 + 2), g['plain'], font=font, fill=col)
    dr.text((x0 - X0 + 1, y0 - Y0 - 16), str(i + 1), font=small, fill=(0, 120, 0))
ov.save(os.path.join(ROOT, 'results', 'overlay.png'))
# glyph sheet: every occurrence grouped by plaintext letter
order = sorted(d['key'].items(), key=lambda kv: (kv[1]['plain'], kv[0]))
cell = 90; rows = []
for lab, info in order:
    occ = [g for g in d['glyphs'] if g['label'] == lab]
    rows.append((lab, info, occ))
W = 150 + cell * max(len(r[2]) for r in rows); H = cell * len(rows)
sheet = Image.new('RGB', (W, H), (255, 255, 255)); sd = ImageDraw.Draw(sheet)
for r, (lab, info, occ) in enumerate(rows):
    sd.text((8, r * cell + 25), f"{info['plain']}  [{lab}]", font=font, fill=(0, 0, 0))
    for c, g in enumerate(occ):
        x0, y0, x1, y1 = g['box']
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        side = max(x1 - x0, y1 - y0, 60) + 16
        t = im.crop((int(cx - side / 2), int(cy - side / 2), int(cx + side / 2), int(cy + side / 2)))
        t.thumbnail((cell - 6, cell - 6))
        sheet.paste(t, (150 + c * cell + 3, r * cell + 3))
sheet.save(os.path.join(ROOT, 'results', 'glyph_sheet.png'))
print('ok', ov.size, sheet.size)
