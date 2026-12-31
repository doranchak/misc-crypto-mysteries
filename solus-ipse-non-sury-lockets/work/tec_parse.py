import sys, json
from PIL import Image
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from dotcode_decode import decode_grid
def parse(fn, mod=4):
    im = Image.open(fn).convert('RGBA'); W, H = im.size
    g = []
    for r in range(H // mod):
        row = []
        for c in range(W // mod):
            px = im.getpixel((c*mod + mod//2, r*mod + mod//2))
            row.append(1 if (px[3] > 128 and sum(px[:3]) < 384) else 0)
        g.append(row)
    return g
if __name__ == '__main__':
    for fn in sys.argv[1:]:
        g = parse(fn); r = decode_grid(g)
        print(fn.split('/')[-1], len(g[0]), 'x', len(g), repr(r['text']), r['status'], 'mask', r['mask'], 'data', r['data'])
