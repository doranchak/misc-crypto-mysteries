"""Cut one example crop per glyph code from the scan, as transparent-background PNG data URIs.
Usage: python -I make_sprites.py <scan.png> <transcription.json> <out.json>"""
import sys, json, base64, io
import numpy as np
from PIL import Image
im = np.array(Image.open(sys.argv[1]).convert('L')).astype(float)
t = json.load(open(sys.argv[2]))
PREFER = {'Ee': (2, 0, 1), 'Oo': (2, 2, 1), 'Ao': (2, 1, 0), 'It': (2, 2, 2), 'Tt': (6, 0, 0),
          'Hd': (5, 4, 0), 'Mm': (5, 2, 3), 'Ll': (3, 1, 0), 'Ni': (2, 2, 3), 'Gi': (2, 2, 4),
          'Ww': (6, 2, 0), 'Dd': (2, 2, 0), 'Rr': (2, 1, 1), 'Ss': (6, 2, 2)}
inst = {}
for li, line in enumerate(t['lines']):
    for wi, w in enumerate(line):
        for gi, g in enumerate(w):
            inst.setdefault(g['code'], []).append(((li, wi, gi), g['box']))
out = {}
for code, lst in inst.items():
    box = lst[0][1]
    for pos, b in lst:
        if PREFER.get(code) == pos: box = b
    x0, y0, x1, y1 = box
    c = im[max(0, y0 - 2):y1 + 2, max(0, x0 - 2):x1 + 2]
    a = np.clip((200 - c) / 140, 0, 1)          # ink -> alpha
    rgba = np.zeros(c.shape + (4,), np.uint8); rgba[..., 3] = (a * 255).astype(np.uint8)
    img = Image.fromarray(rgba, 'RGBA')
    s = 1.6
    img = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.LANCZOS)
    buf = io.BytesIO(); img.save(buf, 'PNG', optimize=True)
    out[code] = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
json.dump(out, open(sys.argv[3], 'w'))
print(len(out), 'sprites', sum(len(v) for v in out.values()), 'bytes')
