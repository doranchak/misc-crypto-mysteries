# Contact sheets: all cells of each transcription char side by side (image verification of the ASCII transcriptions)
import sys, os, collections
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grid import find_grid
img, txt, outpre = sys.argv[1], sys.argv[2], sys.argv[3]
rows = [l.strip() for l in open(txt) if l.strip()]
rb, cb = find_grid(img)
ry = [(a + b) // 2 for a, b in rb]; cx = [(a + b) // 2 for a, b in cb]
im = Image.open(img).convert('RGB')
cells = collections.defaultdict(list)
for r in range(20):
    for c in range(17):
        cells[rows[r][c]].append((r, c))
W, H = 60, 66
font = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 30)
sm = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 11)
chars = sorted(cells)
per = 16
for k in range(0, len(chars), per):
    grp = chars[k:k + per]
    maxn = max(len(cells[ch]) for ch in grp)
    sheet = Image.new('RGB', (60 + maxn * (W + 4), len(grp) * (H + 14)), 'white')
    d = ImageDraw.Draw(sheet)
    for i, ch in enumerate(grp):
        y0 = i * (H + 14)
        d.text((10, y0 + 15), ch, fill='red', font=font)
        for j, (r, c) in enumerate(cells[ch]):
            crop = im.crop((cx[c] - 32, ry[r] - 36, cx[c] + 32, ry[r] + 36)).resize((W, H))
            sheet.paste(crop, (60 + j * (W + 4), y0))
            d.text((60 + j * (W + 4) + 2, y0 + H), '%d,%d' % (r + 1, c + 1), fill='blue', font=sm)
    sheet.save('%s_%d.jpg' % (outpre, k // per), quality=85)
print('ok', len(chars))
