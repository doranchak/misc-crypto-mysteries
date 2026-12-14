"""Compute a bounding box per transcribed glyph token (union of its components + manual extras),
write results/tokens.json and per-class contact sheets results/glyphs/<ID>.png, plus crops img/glyphs/<ID>_<n>.png.
Usage: python3.11 -I boxes.py IMG"""
import sys, os, json
from PIL import Image, ImageDraw, ImageFont, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
t = json.load(open(os.path.join(HERE, 'transcription.json')))
comps = json.load(open(os.path.join(ROOT, 'results', 'components.json')))
im = Image.open(sys.argv[1]).convert('RGB')
tokens = []
for nm in ['L1', 'L1c', 'L2', 'L3', 'L4', 'L5', 'L6']:
    y0, y1 = t['bands'][nm]
    cs = sorted([d for d in comps if y0 <= d['cy'] < y1], key=lambda d: d['x'])
    seen = {}
    for pos, (g, idx, flag) in enumerate(t['lines'][nm]):
        xs0 = min(cs[i]['x'] for i in idx); ys0 = min(cs[i]['y'] for i in idx)
        xs1 = max(cs[i]['x'] + cs[i]['w'] for i in idx); ys1 = max(cs[i]['y'] + cs[i]['h'] for i in idx)
        k = seen.get(g, 0); seen[g] = k + 1
        for key in (f'{nm}:{g}:{k}', f'{nm}:{g}'):
            if key in t['extra']:
                ex = t['extra'][key]; xs0, ys0, xs1, ys1 = min(xs0, ex[0]), min(ys0, ex[1]), max(xs1, ex[2]), max(ys1, ex[3])
                break
        tokens.append(dict(line=nm, pos=pos, id=g, flag=flag, box=[xs0, ys0, xs1, ys1]))
json.dump(tokens, open(os.path.join(ROOT, 'results', 'tokens.json'), 'w'), indent=0)
# crops
gd = os.path.join(ROOT, 'img', 'glyphs'); os.makedirs(gd, exist_ok=True)
sd = os.path.join(ROOT, 'results', 'glyphs'); os.makedirs(sd, exist_ok=True)
by = {}
for tk in tokens:
    if tk['flag'] == 'smudge': continue
    by.setdefault(tk['id'], []).append(tk)
font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 16)
for g, lst in by.items():
    tiles = []
    for n, tk in enumerate(lst):
        x0, y0, x1, y1 = tk['box']; pad = 14
        # fixed-height crop centred on the glyph for comparability
        cy = (y0 + y1) // 2; h = max(130, y1 - y0 + 2 * pad); w = max(x1 - x0 + 2 * pad, 60)
        cx = (x0 + x1) // 2
        c = im.crop((cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2))
        c.save(os.path.join(gd, f'{g}_{n}.png'))
        tiles.append((c, f"{tk['line']}#{tk['pos']}" + ('*' if tk['flag'] else '')))
    W = sum(c.width for c, _ in tiles) + 8 * len(tiles); H = max(c.height for c, _ in tiles) + 22
    sheet = Image.new('RGB', (W, H), 'white'); dr = ImageDraw.Draw(sheet); x = 0
    for c, lab in tiles:
        sheet.paste(c, (x, 22)); dr.text((x + 2, 2), lab, fill=(200, 0, 0), font=font); x += c.width + 8
    sheet.save(os.path.join(sd, f'{g}.png'))
print(len(tokens), {g: len(v) for g, v in by.items()})
