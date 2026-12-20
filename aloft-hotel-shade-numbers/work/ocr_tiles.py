"""OCR the shade photo in overlapping tiles with tesseract (digits only).
Writes results/ocr_tiles.json: list of {x0,y0,x1,y1,lines:[...]}."""
import json, subprocess, sys, os, tempfile
from PIL import Image, ImageOps
src = sys.argv[1]; out = sys.argv[2]
im = Image.open(src).convert('L')
W, H = im.size
res = []
tw, th = 900, 700
for y0 in range(0, H - 200, 350):
    for x0 in range(0, W - 300, 450):
        x1, y1 = min(W, x0 + tw), min(H, y0 + th)
        tile = im.crop((x0, y0, x1, y1))
        tile = ImageOps.autocontrast(tile, cutoff=1)
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
            tile.save(f.name)
            p = subprocess.run(['tesseract', f.name, '-', '--psm', '6', '-c',
                                'tessedit_char_whitelist=0123456789'],
                               capture_output=True, text=True)
            os.unlink(f.name)
        lines = [l.strip().replace(' ', '') for l in p.stdout.splitlines() if l.strip()]
        res.append(dict(x0=x0, y0=y0, x1=x1, y1=y1, lines=lines))
        print(x0, y0, len(lines), file=sys.stderr)
json.dump(res, open(out, 'w'), indent=1)
