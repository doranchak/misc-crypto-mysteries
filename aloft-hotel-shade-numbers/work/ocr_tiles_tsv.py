"""OCR the shade photo in overlapping tiles with tesseract (digits only), keeping word boxes.
Writes JSON list of {text, left, top, width, height, conf} in full-image pixel coordinates."""
import json, subprocess, sys, os, tempfile, csv, io
from PIL import Image, ImageOps
src = sys.argv[1]; out = sys.argv[2]
im = Image.open(src).convert('L')
W, H = im.size
res = []
tw, th = 900, 700
for y0 in range(0, H - 200, 350):
    for x0 in range(0, W - 300, 450):
        x1, y1 = min(W, x0 + tw), min(H, y0 + th)
        tile = ImageOps.autocontrast(im.crop((x0, y0, x1, y1)), cutoff=1)
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
            tile.save(f.name)
            p = subprocess.run(['tesseract', f.name, '-', '--psm', '6', '-c',
                                'tessedit_char_whitelist=0123456789', 'tsv'],
                               capture_output=True, text=True)
            os.unlink(f.name)
        rd = csv.DictReader(io.StringIO(p.stdout), delimiter='\t', quoting=csv.QUOTE_NONE)
        for r in rd:
            if r['level'] == '5' and r['text'].strip():
                res.append(dict(text=r['text'].strip(), left=int(r['left']) + x0, top=int(r['top']) + y0,
                                width=int(r['width']), height=int(r['height']), conf=float(r['conf']),
                                tile=[x0, y0]))
json.dump(res, open(out, 'w'))
print(len(res))
