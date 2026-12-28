"""Render img/interlinear.png: first 30 columns of the two cipher lines with the decoded letters."""
import sys
from PIL import Image, ImageDraw, ImageFont
F = sys.argv[1]; sys.path.insert(0, F + '/work')
from codec import dec_pair, VOW
l1, l2 = open(F + '/src/reddit-saved-page/ciphertext.txt').read().split()[:2]
N = 30; cw, x0 = 34, 150
font = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 30)
small = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 17)
W, H = x0 + N * cw + 30, 300
im = Image.new('RGB', (W, H), (251, 250, 247)); d = ImageDraw.Draw(im)
labels = [('source', 40), ('instruction', 100), ('plaintext', 200)]
for t, y in labels: d.text((14, y + 8), t, font=small, fill=(102, 112, 133))
for i in range(N):
    s, k = l1[i], l2[i]; p, r = dec_pair(s, k); x = x0 + i * cw
    if r == 'shift': d.rectangle([x - 2, 34, x + cw - 6, 150], fill=(251, 239, 208))
    for ch, y, col in ((s, 40, (29, 43, 143)), (k, 100, (180, 80, 26))):
        d.text((x + 2, y), ch, font=font, fill=col)
    d.line([x + 12, 150, x + 12, 190], fill=(200, 195, 185), width=2)
    d.text((x + 2, 200), p, font=font, fill=(47, 125, 79) if p in VOW else (107, 63, 160))
d.text((x0, 252), 'IT IS THE OBVIOUS WHICH IS SO DIFF...   shaded = shift rule, plain = midpoint rule', font=small, fill=(102, 112, 133))
im.save(F + '/img/interlinear.png')
print(im.size)
