# Build per-glyph data (boxes + readings), transcription files, web image and glyph sprite for the report
import json, os, sys, collections
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
im = Image.open(os.path.join(ROOT, 'src', '2tgnrdiafv7b1.jpg')).convert('RGB')
A = np.asarray(im).astype(float)
U = json.load(open(os.path.join(ROOT, 'results', 'units_auto.json')))['units']
raw = {}
for l in open(os.path.join(HERE, 'labels.txt'), encoding='utf-8'):
    if l[:2].isdigit(): raw[int(l[:2])] = l[4:].split()
def inkcols(x0, x1, y0, y1):
    reg = A[y0:y1, x0:x1]; lum = reg.mean(2)
    ink = (lum < np.percentile(lum, 60) - 40) & ((reg[..., 2] - reg[..., 1]) > 10)
    return ink.sum(0)
VARIANT = {'#': ('ㅒ', 'bars cross both strokes'), '†': ('ㅓ', 'bar crosses the stroke'), '‡': ('ㅑ', 'two bars cross the stroke'), 'ㅈ': ('ㅈ', '')}
atoms = []  # atomic glyphs in reading order
for k in sorted(raw):
    us = [u for u in U if u['line'] == k - 1]; toks = raw[k]; assert len(us) == len(toks), k
    for u, t in zip(us, toks):
        if t == '+':
            p = atoms[-1]; p['x0'] = min(p['x0'], u['x0']); p['x1'] = max(p['x1'], u['x1']); p['y0'] = min(p['y0'], u['y0']); p['y1'] = max(p['y1'], u['y1']); continue
        parts = t.split('|')
        if len(parts) == 1:
            xs = [(u['x0'], u['x1'])]
        else:  # split box at the weakest ink column in the middle region
            prof = inkcols(u['x0'], u['x1'], u['y0'], u['y1']); w = u['x1'] - u['x0']
            lo, hi = int(w * 0.3), int(w * 0.7); cut = u['x0'] + lo + int(np.argmin(prof[lo:hi]))
            xs = [(u['x0'], cut), (cut, u['x1'])]
        for g, (a0, a1) in zip(parts, xs):
            q = g.endswith('?'); g = g.rstrip('?')
            atoms.append(dict(line=k, glyph=g, unsure=q, x0=a0, x1=a1, y0=u['y0'], y1=u['y1']))
# group into display glyphs: ㄱㄱ->ㄲ, ㅂㅂ->ㅃ, ㅅㅅ->ㅆ, ㅓ(or †)+ㅣ->ㅔ  (within a line only)
PAIR = {('ㄱ', 'ㄱ'): 'ㄲ', ('ㅂ', 'ㅂ'): 'ㅃ', ('ㅅ', 'ㅅ'): 'ㅆ', ('ㅓ', 'ㅣ'): 'ㅔ', ('†', 'ㅣ'): 'ㅔ'}
disp = []; i = 0
while i < len(atoms):
    a = atoms[i]; b = atoms[i + 1] if i + 1 < len(atoms) else None
    c = atoms[i + 2] if i + 2 < len(atoms) else None
    if (b and c and b['line'] == a['line'] == c['line'] and (a['glyph'], b['glyph']) in PAIR and (b['glyph'], c['glyph']) in PAIR
            and (c['x0'] - b['x1']) < (b['x0'] - a['x1'])):
        tight_next = True
    else:
        tight_next = False
    if not tight_next and b and b['line'] == a['line'] and (a['glyph'], b['glyph']) in PAIR:
        g = PAIR[(a['glyph'], b['glyph'])]
        disp.append(dict(line=a['line'], j=g, atoms=a['glyph'] + b['glyph'], form=('ㅓ with bar crossing, then ㅣ' if a['glyph'] == '†' else 'written as two separate letters'),
                         unsure=a['unsure'] or b['unsure'], x0=min(a['x0'], b['x0']), x1=max(a['x1'], b['x1']), y0=min(a['y0'], b['y0']), y1=max(a['y1'], b['y1']), gap=b['x0'] - a['x1']))
        i += 2; continue
    j, form = VARIANT.get(a['glyph'], (a['glyph'], ''))
    disp.append(dict(line=a['line'], j=j, atoms=a['glyph'], form=form, unsure=a['unsure'], x0=a['x0'], x1=a['x1'], y0=a['y0'], y1=a['y1']))
    i += 1
for n, d in enumerate(disp): d['i'] = n
json.dump(dict(atoms=atoms, glyphs=disp), open(os.path.join(ROOT, 'results', 'glyphs.json'), 'w'), ensure_ascii=False)
# transcription files
with open(os.path.join(ROOT, 'results', 'transcription.txt'), 'w', encoding='utf-8') as f:
    f.write('# r/codes 14hg3m3 "Is this a code?" - transcription of the library-book page (27 lines)\n')
    f.write('# Section A: atomic letters as written (compound letters split, e.g. ㄱ ㄱ). Variant forms: # = ㅒ with bars crossing both strokes,\n')
    f.write('#   † = ㅓ/ㅏ-type stroke with the bar crossing it, ‡ = ㅑ/ㅕ-type stroke with two crossing bars. ? = uncertain reading.\n')
    f.write('# Section B: grouped reading (ㄱㄱ=ㄲ, ㅂㅂ=ㅃ, ㅅㅅ=ㅆ, ㅓㅣ=ㅔ; # -> ㅒ, † -> ㅓ, ‡ -> ㅑ).\n\n[A]\n')
    for k in sorted(raw):
        f.write(f"{k:02d}: " + ' '.join((a['glyph'] + ('?' if a['unsure'] else '')) for a in atoms if a['line'] == k) + '\n')
    f.write('\n[B]\n')
    for k in sorted(raw):
        f.write(f"{k:02d}: " + ''.join(d['j'] for d in disp if d['line'] == k) + '\n')
# web image (half size)
os.makedirs(os.path.join(ROOT, 'img'), exist_ok=True)
im.resize((600, 800), Image.LANCZOS).save(os.path.join(ROOT, 'img', 'page.jpg'), quality=85)
# glyph sprite: one clear example per display class (largest-area, non-unsure), 72x72 cells
cls = collections.OrderedDict()
order = 'ㄱㄲㅁㅂㅃㅅㅆㅇㅈㅊㅌㅎㅏㅐㅑㅒㅓㅔㅕㅗㅛㅜㅠㅣ'
for c in order: cls[c] = None
for d in disp:
    if d['unsure'] or d['form'] not in ('', 'written as two separate letters'): continue
    if d['j'] in cls and cls[d['j']] is None: cls[d['j']] = d
extra = {'#': next(d for d in disp if d['atoms'] == '#'), '†': next(d for d in disp if d['atoms'] == '†'), '‡': next(d for d in disp if d['atoms'] == '‡')}
items = [(c, d) for c, d in cls.items() if d] + list(extra.items())
S = 72; sprite = Image.new('RGB', (S * len(items), S), 'white'); index = {}
for n, (c, d) in enumerate(items):
    pad = 10; box = (d['x0'] - pad, d['y0'] - pad, d['x1'] + pad, d['y1'] + pad)
    g = im.crop(box); s = (S - 4) / max(g.width, g.height); g = g.resize((max(1, int(g.width * s)), max(1, int(g.height * s))), Image.LANCZOS)
    cell = Image.new('RGB', (S, S), (236, 238, 246)); cell.paste(g, ((S - g.width) // 2, (S - g.height) // 2)); sprite.paste(cell, (n * S, 0))
    index[c] = dict(n=n, line=d['line'], i=d['i'])
sprite.save(os.path.join(ROOT, 'img', 'glyphs.jpg'), quality=88)
json.dump(index, open(os.path.join(ROOT, 'results', 'sprite_index.json'), 'w'), ensure_ascii=False)
print('atoms', len(atoms), 'display glyphs', len(disp), 'sprite cells', len(items))
print(collections.Counter(d['j'] for d in disp).most_common())
