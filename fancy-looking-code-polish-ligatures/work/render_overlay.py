# Render the segmentation boxes on the hi-res photo (check image for me; also used for img/overlay.jpg)
import sys, json
sys.path.insert(0, 'work')
from segmentation import LINES, PUNCT
from PIL import Image, ImageDraw, ImageFont
im = Image.open('src/threads/DSaeBhijVRs_note_3252x1829.webp').convert('RGB')
d = ImageDraw.Draw(im, 'RGBA')
try: font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 34)
except Exception: font = ImageFont.load_default()
col = {'h': (0, 150, 0), 'm': (230, 140, 0), 'l': (220, 0, 0)}
for line in LINES:
    for word, wb, letters in line:
        d.rectangle(wb, outline=(60, 60, 255, 160), width=3)
        for L, b, c in letters:
            d.rectangle(b, outline=col[c] + (200,), width=3)
            d.text(((b[0] + b[2]) / 2 - 10, (b[1] + b[3]) / 2 - 17), L, fill=col[c] + (255,), font=font)
im.resize((im.width // 2, im.height // 2)).save(sys.argv[1], quality=88)
n = sum(len(l) for line in LINES for _, _, l in line)
print('letters', n, 'words', sum(len(line) for line in LINES))
