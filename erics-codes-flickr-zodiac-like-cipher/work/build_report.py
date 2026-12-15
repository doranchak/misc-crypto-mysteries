#!/opt/homebrew/bin/python3.11
"""Build index.html for the "Eric's Codes" report from the transcription, the page image and template.html.
Run from the folder root:  /opt/homebrew/bin/python3.11 -I work/build_report.py
"""
import base64, io, json, os, sys
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'work'))
from parse_tx import load

KEY = {'α': 'A', 'Ψ': 'B', 'Σ': 'C', 'ϙ': 'D', 'ꓘ': 'E', 'Λ': 'F', '⦵': 'G', 'λ': 'H', '⊥': 'I', 'ϖ': 'J',
       'θ': 'L', '⎅': 'M', 'μ': 'N', '⌖': 'O', 'Ω': 'P', 'ψ': 'R', '#': 'S', 'Δ': 'T', 'A': 'U', 'β': 'V',
       'φ': 'W', 'Γ': 'Y'}
DESC = {
    'α': 'Greek small alpha', 'Ψ': 'Greek capital psi', 'Σ': 'flat-topped "3" / ezh (Ʒ); cf. the Zodiac\'s backwards E',
    'ϙ': '"6"-shaped loop on a descender (koppa-like; maybe a cursive delta)', 'ꓘ': 'mirrored K',
    'Λ': 'Greek capital lambda', '⦵': 'circle on a long horizontal bar', 'λ': 'Greek small lambda',
    '⊥': 'upside-down T', 'ϖ': 'pi variant (ϖ, "omega-pi")', 'θ': 'Greek small theta, slanted',
    '⎅': 'small box on a long vertical stem', 'μ': 'Greek small mu', '⌖': 'crosshair: circle on a long cross (the Zodiac\'s signature)',
    'Ω': 'Greek capital omega', 'ψ': 'looped "ω" with a tall stem (cursive psi)', '#': 'hash / double cross on a long stem',
    'Δ': 'Greek capital delta', 'A': 'Latin A (or capital alpha)', 'β': 'Greek small beta', 'φ': 'circle on a vertical stem (phi)',
    'Γ': 'Greek capital gamma'}
# what the same (or a closely similar) shape stands for in the Zodiac's solved 408 cipher
Z408 = {'⌖': 'D', '⦵': 'H', 'φ': 'N', 'Δ': 'I', '⊥': 'R', 'ꓘ': 'I', 'Λ': 'N', 'Σ': 'C (Ǝ)', 'A': 'W', 'θ': 'M (loosely)'}
BANDS = [(110, 176), (218, 282), (322, 390), (426, 490), (525, 584), (633, 696), (737, 802), (837, 899), (939, 1001),
         (1022, 1120), (1136, 1214), (1237, 1313), (1347, 1412), (1456, 1520), (1551, 1622), (1658, 1729), (1760, 1826),
         (1866, 1934), (1963, 2042), (2064, 2137), (2165, 2237), (2269, 2348), (2374, 2447), (2472, 2566)]
COLS = [197, 315, 430, 545, 662, 777, 887, 1001, 1116, 1228, 1339, 1460, 1579]
ANNOT = {(1, 8), (1, 9), (1, 10), (2, 3), (5, 13), (6, 1), (6, 9), (6, 10), (6, 11), (20, 4), (20, 5), (2, 11), (12, 2)}
SLIPS = {(3, 10): 'β (V) written where Γ (Y) is needed: HATE VOU = HATE YOU',
         (21, 8): '# (S) written where ⊥ (I) is needed: POPULARSTY = POPULARITY'}

im = Image.open(os.path.join(ROOT, 'img/flickr_5423022540_original.jpg')).convert('RGB')
A = np.asarray(im).astype(int)
INK = (A[..., 0] - A[..., 1] > 55) & (A[..., 0] > 110)
W0 = im.width
SC = 1200 / W0

rows = load(os.path.join(ROOT, 'results/transcription.txt'))
cells = []
for r in rows:
    for x in r:
        if x['ins']:
            cx, cy = 1283, 518
        else:
            cx, cy = COLS[x['col'] - 1], (BANDS[x['row'] - 1][0] + BANDS[x['row'] - 1][1]) // 2
            # refine to the ink centroid of the glyph (ignore the small dot by using a narrow window)
            win = INK[cy - 45:cy + 45, cx - 40:cx + 40]
            ys, xs = np.nonzero(win)
            if len(xs) > 30:
                cx, cy = int(cx - 40 + np.median(xs)), int(cy - 45 + np.median(ys))
        cells.append(dict(r=x['row'], c=x['col'], g=x['g'], p=KEY[x['g']], dot=x['dot'], ins=x['ins'],
                          x=round(cx * SC, 1), y=round(cy * SC, 1),
                          slip=SLIPS.get((x['row'], x['col']), '')))

# words (dots are complete word dividers)
w = 0
for i, c in enumerate(cells):
    c['w'] = w
    if c['dot']: w += 1
words = {}
for c in cells: words.setdefault(c['w'], []).append(c['p'])
wordlist = [''.join(words[k]) for k in sorted(words)]

# representative glyph crops
def crop_uri(cx, cy, size=118, out=60):
    c = im.crop((cx - size // 2, cy - size // 2, cx + size // 2, cy + size // 2)).resize((out, out), Image.LANCZOS)
    bio = io.BytesIO(); c.save(bio, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(bio.getvalue()).decode()

rep = {}
# prefer a clean instance: not annotated, no dot after it, no dot after its left neighbour (dots sit between cells)
for strict in (True, False):
    for i, c in enumerate(cells):
        if c['g'] in rep or (c['r'], c['c']) in ANNOT or c['ins'] or c['slip']: continue
        prevdot = i > 0 and cells[i - 1]['dot'] and cells[i - 1]['r'] == c['r']
        if strict and (c['dot'] or prevdot): continue
        rep[c['g']] = crop_uri(int(c['x'] / SC), int(c['y'] / SC), size=104)
from collections import Counter
cnt = Counter(c['g'] for c in cells)
keyrows = []
for g, L in sorted(KEY.items(), key=lambda t: t[1]):
    keyrows.append(dict(g=g, p=L, n=cnt[g], d=DESC[g], z=Z408.get(g, ''), img=rep[g]))

data = dict(cells=cells, key=KEY, keyrows=keyrows, words=wordlist, imgW=1200, imgH=round(im.height * SC))
tpl = open(os.path.join(ROOT, 'work/template.html'), encoding='utf8').read()
tx = open(os.path.join(ROOT, 'results/transcription.txt'), encoding='utf8').read()
html = tpl.replace('/*DATA*/', 'const DATA=' + json.dumps(data, ensure_ascii=False) + ';')
html = html.replace('<!--TRANSCRIPTION-->', tx.replace('&', '&amp;').replace('<', '&lt;'))
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf8').write(html)
print('cells', len(cells), 'words', len(wordlist), 'bytes', len(html))
