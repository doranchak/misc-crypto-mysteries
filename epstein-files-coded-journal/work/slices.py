"""Cut a page into horizontal slices, enhance and upscale for reading.
usage: slices.py IMG OUTDIR TAG mode y0:y1 [y0:y1 ...] [--scale 2] [--x x0:x1]"""
import sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from strips import enhance
args = sys.argv[1:]
img, outdir, tag, mode = args[:4]
scale = 2.0; xr = None; ys = []
k = 4
while k < len(args):
    if args[k] == '--scale': scale = float(args[k+1]); k += 2; continue
    if args[k] == '--x': xr = tuple(map(int, args[k+1].split(':'))); k += 2; continue
    ys.append(tuple(map(int, args[k].split(':')))); k += 1
im = Image.open(img).convert('RGB')
x0, x1 = xr if xr else (50, im.width)
os.makedirs(outdir, exist_ok=True)
for n, (y0, y1) in enumerate(ys):
    c = enhance(im.crop((x0, y0, x1, y1)), mode)
    c = c.resize((int(c.width*scale), int(c.height*scale)), Image.LANCZOS)
    p = f'{outdir}/{tag}_{n:02d}.png'; c.save(p); print(p, c.size)
