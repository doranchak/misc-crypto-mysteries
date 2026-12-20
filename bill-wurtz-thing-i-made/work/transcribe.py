"""Turn the automatic glyph boxes into the checked transcription.
Manual fixes are listed below; glyph classes were assigned by eye from
zoomed crops. Writes results/transcription.json and a contact sheet."""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parent.parent
auto = json.load(open(ROOT / 'results/glyph_boxes_auto.json'))

# glyph classes: id -> (display character, short description)
CLASSES = {
  'L':    ('L', 'L shape (in the bubble with an extra stroke under it)'),
  'plus': ('+', 'plus sign'),
  'gam':  ('Γ', 'Greek capital gamma (T missing its left arm)'),
  'del':  ('∂', 'round d / partial-derivative sign'),
  'three':('3', 'digit 3'),
  'zero': ('0', 'digit 0 / ring'),
  'F':    ('F', 'capital F'),
  'odot': ('⊙', 'circle with a dot'),
  'two':  ('2', 'digit 2'),
  'four': ('4', 'digit 4, also drawn as an A with a long crossbar'),
  'N':    ('N', 'capital N'),
  'pi':   ('Π', 'Greek capital pi'),
  'phi':  ('Φ', 'circle with a vertical stroke'),
}
LINES = [  # id, where on the sheet, glyph classes in reading order
  ('B1', 'speech bubble, line 1', 'L plus gam del | three zero F plus zero gam'),
  ('B2', 'speech bubble, line 2', 'odot | gam two three zero four | three zero F plus'),
  ('B3', 'speech bubble, line 3', 'zero gam N pi'),
  ('L1', 'left, line 1', 'dash del odot three phi'),
  ('L2', 'left, line 2', 'gam two plus | gam two three zero four'),
  ('L3', 'left, line 3', 'three zero F plus zero gam N pi'),
  ('R1', 'right, after “Created by”', 'latin_a | gam two three zero four'),
  ('R2', 'right, next line', 'three zero F plus zero gam N pi'),
  ('U1', 'under the drawing, line 1', 'gam two three zero four | three zero F plus zero gam N pi'),
  ('U2', 'under the drawing, line 2', 'blackout | three zero F plus zero gam N pi'),
  ('E1', 'right edge, written turned 90° (read top to bottom)', 'L plus gam del'),
]
boxes = {k: [list(b) for b in v] for k, v in auto.items()}
boxes['B1'] = boxes['B1'][:-1]                       # last component = bubble outline
r = boxes['R1']; boxes['R1'] = r[:5] + [[r[5][0], min(r[5][1], r[6][1]), r[6][2], max(r[5][3], r[6][3])]]  # A-shaped G was in 2 pieces
r = boxes['R2']; boxes['R2'] = [[2846, 1424, 2908, 1500], [2878, 1424, 2955, 1520]] + r[1:]  # 3 and 0 touch
e = boxes['E1']; boxes['E1'] = [e[0], e[1], [e[2][0], e[2][1], e[2][2], 805], [e[2][0], 800, e[2][2], e[2][3]]]
boxes['B1'][0][3] += 12                               # include the stroke under the bubble's L

out = []
for lid, where, seq in LINES:
    toks = seq.split()
    gl = [t for t in toks if t != '|']
    assert len(gl) == len(boxes[lid]), (lid, len(gl), len(boxes[lid]))
    word, words, i = [], [], 0
    for t in toks:
        if t == '|':
            words.append(word); word = []; continue
        word.append({'cls': t, 'box': boxes[lid][i]}); i += 1
    words.append(word)
    out.append({'id': lid, 'where': where, 'rotated': lid == 'E1', 'words': words})
json.dump({'classes': CLASSES, 'lines': out}, open(ROOT / 'results/transcription.json', 'w'), ensure_ascii=False, indent=1)

# contact sheet: every glyph crop grouped by class, for checking
im = Image.open(ROOT / 'src/thing-i-made.png').convert('RGB')
groups = {}
for L in out:
    for w in L['words']:
        for g in w:
            c = im.crop(tuple(g['box']))
            if L['rotated']: c = c.rotate(90, expand=True)
            c.thumbnail((70, 70)); groups.setdefault(g['cls'], []).append(c)
W = 80; rows = list(groups.items()); ncol = max(len(v) for _, v in rows) + 1
sheet = Image.new('RGB', (W * ncol, W * len(rows)), 'white'); d = ImageDraw.Draw(sheet)
for ri, (k, v) in enumerate(rows):
    d.text((4, ri * W + 30), k, fill='red')
    for ci, c in enumerate(v): sheet.paste(c, ((ci + 1) * W, ri * W))
sheet.save(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'results/contact_sheet.png')
for k, v in rows: print(k, len(v))
