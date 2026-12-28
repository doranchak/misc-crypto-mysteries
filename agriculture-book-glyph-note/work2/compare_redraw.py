"""Compare the first posted image (AI redraw, results/glyphs.json) with the real photo (results2/glyphs2.json):
global alignment per line of the class sequences, counts of same / different / unmatched glyphs, and a
side-by-side picture of selected lines (results2/redraw_<line>.jpg)."""
import json, os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = json.load(open(HERE + '/results/glyphs.json')); b = json.load(open(HERE + '/results2/glyphs2.json'))
REN = {'HBAR': 'H', 'ZBAR': 'ZS'}
def align(x, y):
    n, m = len(x), len(y); S = [[0.0] * (m + 1) for _ in range(n + 1)]; P = [[None] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1): S[i][0] = -0.6 * i; P[i][0] = 'u'
    for j in range(1, m + 1): S[0][j] = -0.6 * j; P[0][j] = 'l'
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            c = [(S[i - 1][j - 1] + (1 if x[i - 1] == y[j - 1] else -0.2), 'd'), (S[i - 1][j] - 0.6, 'u'), (S[i][j - 1] - 0.6, 'l')]
            S[i][j], P[i][j] = max(c)
    i, j, same, diff, ga, gb, pairs = n, m, 0, 0, 0, 0, []
    while i or j:
        p = P[i][j]
        if p == 'd': i -= 1; j -= 1; pairs.append((x[i], y[j])); same += x[i] == y[j]; diff += x[i] != y[j]
        elif p == 'u': i -= 1; ga += 1
        else: j -= 1; gb += 1
    return same, diff, ga, gb, pairs[::-1]
key = json.load(open(HERE + '/work2/key_cs.json')); inv = {g: l for l, gs in key.items() for g in gs}
out = {'lines': {}}; tot = [0, 0, 0, 0]; subs = {}; lt = [0, 0, 0]
for ln in b:
    x = [REN.get(g[0], g[0]) for g in a[ln]]; y = [g[0] for g in b[ln]]
    s, d, ga, gb, pairs = align(x, y); out['lines'][ln] = {'first_image': len(x), 'photo': len(y), 'same': s, 'different': d, 'only_first': ga, 'only_photo': gb}
    tot = [t + v for t, v in zip(tot, (s, d, ga, gb))]
    for p, q in pairs:
        if p != q: subs[f'{q}->{p}'] = subs.get(f'{q}->{p}', 0) + 1
        lq, lp = inv.get(q), inv.get(p)
        if lq and lq.strip() and lq not in ',.#': lt[0] += 1; lt[1] += (lp == lq); lt[2] += (lp is None)
out['letters_in_photo_aligned'] = lt[0]; out['same_letter_in_first_image'] = lt[1]; out['first_image_class_not_in_key'] = lt[2]
out['total'] = dict(zip(['same', 'different', 'only_first', 'only_photo'], tot))
out['top_substitutions_photo_to_first'] = sorted(subs.items(), key=lambda kv: -kv[1])[:25]
json.dump(out, open(HERE + '/results2/redraw_compare.json', 'w'), indent=1)
print(out['total'], out['top_substitutions_photo_to_first'][:12])
A = Image.open(HERE + '/images/original.png').convert('RGB'); B = Image.open(HERE + '/images/photo2.png').convert('RGB')
font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 18)
def linecrop(im, gl, W):
    bx = [g[1] for g in gl]; c = im.crop((min(q[0] for q in bx) - 6, min(q[1] for q in bx) - 6, max(q[2] for q in bx) + 6, max(q[3] for q in bx) + 6))
    return c.resize((W, int(c.height * W / c.width)), Image.LANCZOS)
for ln in ('B7', 'B8', 'K10'):
    W = 1400; ca, cb = linecrop(A, a[ln], W), linecrop(B, b[ln], W)
    o = Image.new('RGB', (W, ca.height + cb.height + 60), 'white'); d = ImageDraw.Draw(o)
    d.text((4, 2), f'{ln} in the first posted image (1024x1536)', fill=(185, 28, 28), font=font); o.paste(ca, (0, 24))
    d.text((4, ca.height + 32), f'{ln} in the real photo (2288x2864)', fill=(4, 120, 87), font=font); o.paste(cb, (0, ca.height + 56))
    o.save(f'{HERE}/results2/redraw_{ln}.jpg', quality=85)
