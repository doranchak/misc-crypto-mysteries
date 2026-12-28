# compare.py out.png label:x0,y0,x1,y1 ... : grey crops side by side, each scaled to height 260
import sys
from PIL import Image, ImageOps, ImageDraw
g = ImageOps.grayscale(Image.open('src/threads/DSaeBhijVRs_note_3252x1829.webp'))
tiles = []
for a in sys.argv[2:]:
    lab, box = a.split(':'); b = tuple(map(int, box.split(',')))
    c = ImageOps.autocontrast(g.crop(b), cutoff=1)
    H = 260; W = int(c.width * H / c.height); c = c.resize((W, H), Image.LANCZOS).convert('RGB')
    t = Image.new('RGB', (W, H + 18), 'white'); t.paste(c, (0, 18)); ImageDraw.Draw(t).text((3, 3), lab, fill=(200, 0, 0)); tiles.append(t)
W = sum(t.width for t in tiles) + 8 * len(tiles)
out = Image.new('RGB', (W, 278), (230, 230, 230)); x = 0
for t in tiles: out.paste(t, (x, 0)); x += t.width + 8
out.save(sys.argv[1])
