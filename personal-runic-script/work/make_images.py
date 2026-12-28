"""Make report images: medoid glyph exemplar per rune label (img/glyphs/), a 1400-px photo for the overlay,
1400-px line strips, and a JPEG copy of the full photo (src/reddit/79vkcjogqgm51.jpg). Also scaled boxes -> results/boxes_1400.json"""
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from transcript import TOKENS, PUNCT
src = sys.argv[1]
SKIP_BIG = len(sys.argv) > 2 and sys.argv[2] == 'glyphs-only'
im = Image.open(src).convert('RGB')
boxes = json.load(open('results/glyph_boxes.json'))
os.makedirs('img/glyphs', exist_ok=True)
PN = {'.': 'p_dot', '//': 'p_dslash', ':_': 'p_face', './': 'p_dotslash', '>': 'p_arrow'}
inst = {}
for li, (toks, bb) in enumerate(zip(TOKENS, boxes)):
    for t, b in zip(toks, bb): inst.setdefault(t, []).append(b)
g = im.convert('L')
for t, bl in inst.items():
    arrs = []
    for b in bl:
        c = g.crop((b[0] - 8, b[1] - 8, b[2] + 8, b[3] + 8)).resize((48, 96))
        arrs.append(np.asarray(c, dtype=float) / 255)
    A = np.stack(arrs); mean = A.mean(0)
    k = int(np.argmin(((A - mean) ** 2).sum((1, 2))))
    b = bl[k]
    pad = 14
    c = im.crop((b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad))
    # blank out neighbouring glyphs: paint everything outside the box (+3 px) with the local paper colour
    a = np.asarray(c).copy(); paper = np.median(a.reshape(-1, 3)[np.asarray(c.convert('L')).reshape(-1) > 120], axis=0)
    m = np.ones(a.shape[:2], bool); m[pad - 3:a.shape[0] - pad + 3, pad - 3:a.shape[1] - pad + 3] = False
    a[m] = paper.astype(np.uint8); c = Image.fromarray(a)
    H = 96 if t not in PUNCT else 96
    c = c.resize((max(8, round(c.width * H / c.height)), H), Image.LANCZOS)
    c.save(f'img/glyphs/{PN.get(t, t)}.png')
if SKIP_BIG: sys.exit(0)
# photo for overlay
W = 1400; s = W / im.width
im.resize((W, round(im.height * s)), Image.LANCZOS).save('img/photo_1400.jpg', quality=85)
json.dump([[[round(v * s, 1) for v in b] for b in bb] for bb in boxes], open('results/boxes_1400.json', 'w'))
im.save('src/reddit/79vkcjogqgm51.jpg', quality=90)
for f in sorted(os.listdir('img')):
    if f.startswith('line') and f.endswith('.jpg'):
        L = Image.open('img/' + f); L.resize((1400, round(L.height * 1400 / L.width)), Image.LANCZOS).save('img/' + f, quality=85)
print('glyphs', len(inst))
