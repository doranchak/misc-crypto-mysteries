# Render atoms as a clean high-resolution reconstruction (darker = stronger coefficient).
import sys, json
from PIL import Image, ImageDraw
atoms = json.load(open(sys.argv[1])); out = sys.argv[2]
Z = float(sys.argv[3]) if len(sys.argv) > 3 else 12
s = 5.4
x0, y0, x1, y1 = [float(v) for v in sys.argv[4].split(',')] if len(sys.argv) > 4 else (0, 0, 140, 78)
im = Image.new('RGB', (int((x1-x0)*Z), int((y1-y0)*Z)), (245, 245, 240)); dr = ImageDraw.Draw(im)
def P(x, y): return ((x-x0)*Z, (y-y0)*Z)
for a in sorted(atoms, key=lambda a: a['c']):
    c = a['c']; g = int(max(0, min(200, 255*(1-c))))
    col = (g, g, g) if c >= 0.6 else (230, 120, 120)
    x, y = a['x'], a['y']; t = a['t']
    W = max(2, int(Z*0.45))
    if t == 'H': dr.line([P(x, y), P(x+s, y)], fill=col, width=W)
    elif t == 'V': dr.line([P(x, y), P(x, y+s)], fill=col, width=W)
    elif t == 'D': dr.line([P(x, y), P(x+s, y+s)], fill=col, width=W)
    elif t == 'U': dr.line([P(x, y+s), P(x+s, y)], fill=col, width=W)
    elif t == 'h': dr.line([P(x, y), P(x+s/2, y)], fill=col, width=W)
    elif t == 'v': dr.line([P(x, y), P(x, y+s/2)], fill=col, width=W)
    elif t == 'P':
        R = Z*0.7; X, Y = P(x, y); dr.ellipse([X-R, Y-R, X+R, Y+R], fill=col)
im.save(out)
