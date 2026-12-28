"""Render each line of the real photo with the decoded Czech letter under every glyph
(results2/interlinear/<line>.jpg). Space glyphs are marked with a grey '·'."""
import json, os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
key = json.load(open(HERE + '/work2/key_cs.json')); inv = {g: l for l, gs in key.items() for g in gs}
gl = json.load(open(HERE + '/results2/glyphs2.json'))
im = Image.open(HERE + '/images/photo2.png').convert('RGB')
font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 30)
small = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 13)
os.makedirs(HERE + '/results2/interlinear', exist_ok=True)
for ln, v in gl.items():
    y0 = min(b[1][1] for b in v) - 10; y1 = max(b[1][3] for b in v) + 10
    x0 = max(0, min(b[1][0] for b in v) - 10); x1 = max(b[1][2] for b in v) + 10
    crop = im.crop((x0, y0, x1, y1))
    out = Image.new('RGB', (crop.width, crop.height + 70), 'white'); out.paste(crop, (0, 0))
    d = ImageDraw.Draw(out)
    for i, (name, b) in enumerate(v):
        cx = (b[0] + b[2]) / 2 - x0; L = inv.get(name, '?')
        d.rectangle((b[0] - x0, b[1] - y0, b[2] - x0, b[3] - y0), outline=(255, 140, 0))
        txt, col = (L, (200, 0, 0)) if L.strip() else ('·', (150, 150, 150))
        w = d.textlength(txt, font=font); d.text((cx - w / 2, crop.height + 4), txt, fill=col, font=font)
        w = d.textlength(str(i + 1), font=small); d.text((cx - w / 2, crop.height + 44), str(i + 1), fill=(90, 90, 90), font=small)
    s = 0.6; out = out.resize((int(out.width * s), int(out.height * s)), Image.LANCZOS)
    out.save(f'{HERE}/results2/interlinear/{ln}.jpg', quality=85)
print('ok')
