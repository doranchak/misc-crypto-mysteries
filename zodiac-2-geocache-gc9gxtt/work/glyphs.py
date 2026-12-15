# Cut one clean glyph image per transcription character (from the current cache image) for the report
import sys, os, io, base64, json
from PIL import Image, ImageOps
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grid import find_grid
img, txt, out = sys.argv[1], sys.argv[2], sys.argv[3]
rows = [l.strip() for l in open(txt) if l.strip()]
rb, cb = find_grid(img); ry = [(a + b) // 2 for a, b in rb]; cx = [(a + b) // 2 for a, b in cb]
im = Image.open(img).convert('L')
res = {}
for r in range(20):
    for c in range(17):
        ch = rows[r][c]
        if ch in res: continue
        g = im.crop((cx[c] - 30, ry[r] - 33, cx[c] + 30, ry[r] + 33)).resize((40, 44), Image.LANCZOS)
        g = ImageOps.autocontrast(g, cutoff=2)
        g = g.point(lambda v: 255 if v > 200 else (0 if v < 70 else v))
        b = io.BytesIO(); g.save(b, 'PNG', optimize=True)
        res[ch] = base64.b64encode(b.getvalue()).decode()
json.dump(res, open(out, 'w'))
print(len(res), sum(len(v) for v in res.values()))
