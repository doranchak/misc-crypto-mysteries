# binz.py x0 y0 x1 y1 scale out.png : blurred+thresholded (clean stroke) crop of the hi-res photo with coordinate grid
import sys, numpy as np, cv2
from PIL import Image, ImageDraw
x0, y0, x1, y1 = map(int, sys.argv[1:5]); s = float(sys.argv[5]); out = sys.argv[6]
g = np.array(Image.open('src/threads/DSaeBhijVRs_note_3252x1829.webp').convert('L')).astype(np.float32)
bg = cv2.GaussianBlur(g, (0, 0), 40)
n = g / (bg + 1)
n = cv2.GaussianBlur(n, (0, 0), 4)
c = n[y0:y1, x0:x1]
TH = float(sys.argv[7]) if len(sys.argv) > 7 else 0.88
th = np.where(c < TH, 0, 255).astype(np.uint8)
im = Image.fromarray(th).resize((int((x1 - x0) * s), int((y1 - y0) * s)), Image.NEAREST).convert('RGB')
d = ImageDraw.Draw(im)
for x in range((x0 // 50 + 1) * 50, x1, 50):
    X = (x - x0) * s; d.line([(X, 0), (X, im.height)], fill=(255, 200, 200) if x % 100 else (255, 120, 120))
    if x % 100 == 0: d.text((X + 2, 2), str(x), fill=(220, 0, 0))
for y in range((y0 // 50 + 1) * 50, y1, 50):
    Y = (y - y0) * s; d.line([(0, Y), (im.width, Y)], fill=(200, 200, 255) if y % 100 else (120, 120, 255))
    if y % 100 == 0: d.text((2, Y + 2), str(y), fill=(0, 0, 220))
# re-draw ink on top of grid
arr = np.array(im); ink = np.array(Image.fromarray(th).resize(im.size, Image.NEAREST)) == 0
arr[ink] = (0, 0, 0); Image.fromarray(arr).save(out)
