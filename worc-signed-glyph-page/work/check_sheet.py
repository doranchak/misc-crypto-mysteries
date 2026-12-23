"""Contact sheet of every glyph crop grouped by code (for checking the segmentation)."""
import sys, json
from PIL import Image, ImageDraw, ImageFont
sp = json.load(open('results/glyph_sprite.json')); S = Image.open('img/glyph_sprite.jpg')
groups = {}
for k, g in enumerate(sp['glyphs']): groups.setdefault(g['code'], []).append((k, g))
rows = []
font = ImageFont.load_default()
W = 1900
canvas = Image.new('RGB', (W, 6000), 'white'); d = ImageDraw.Draw(canvas); y = 0
for code in sorted(groups, key=lambda c: -len(groups[c])):
    x = 60; d.text((4, y + 30), code, fill=(255, 0, 0), font=font)
    for k, g in groups[code]:
        c = S.crop((g['x'], g['y'], g['x'] + g['w'], g['y'] + g['h']))
        if x + c.width > W: x = 60; y += 90
        canvas.paste(c, (x, y)); d.text((x, y + 74), f"{g['line']}.{g['i']}", fill=(0, 0, 255), font=font); x += c.width + 6
    y += 92
canvas = canvas.crop((0, 0, W, y))
h = canvas.height // 3 + 1
for i in range(3): canvas.crop((0, i * h, W, min((i + 1) * h, canvas.height))).save(f'{sys.argv[1]}/check{i}.png')
print(canvas.size)
