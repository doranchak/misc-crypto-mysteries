# Static figures: decoded overlay, plate map, glyph sheet.
import sys, json
from PIL import Image, ImageDraw, ImageFont
D = json.load(open(sys.argv[1])); SRC = sys.argv[2]; OUTDIR = sys.argv[3]
PT = D['plaintext'] + '_'
try:
    font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 22)
    small = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 11)
except Exception:
    font = small = ImageFont.load_default()
im = Image.open(SRC).convert('RGB')
# 1) decoded overlay
ov = im.copy(); d = ImageDraw.Draw(ov, 'RGBA')
for it in D['instances']:
    V = [tuple(v) for v in it['verts']]
    d.polygon(V, outline=(255, 255, 255, 200))
for it in D['instances']:
    V = it['verts']; cx = sum(v[0] for v in V) / 3; cy = sum(v[1] for v in V) / 3
    if not (70 < cx < 1092 and 70 < cy < 1100): continue
    ch = PT[it['msg']]
    tw = d.textlength(ch, font=font)
    d.rectangle([cx - tw / 2 - 3, cy - 13, cx + tw / 2 + 3, cy + 13], fill=(0, 0, 0, 150))
    d.text((cx - tw / 2, cy - 12), ch, font=font, fill=(255, 255, 120, 255))
ov.save(f'{OUTDIR}/decoded_overlay.png')
# 2) plate map
pm = Image.new('RGB', im.size, (25, 25, 25)); d = ImageDraw.Draw(pm)
for a, b, up, c, V in D['plates']:
    d.polygon([tuple(v) for v in V], fill=(235, 235, 235) if c == 1 else (70, 70, 70), outline=(110, 110, 110))
for it in D['instances']:
    d.polygon([tuple(v) for v in it['verts']], outline=(255, 60, 60))
pm.save(f'{OUTDIR}/plate_map.png')
print('ok')
