# Read the partly hidden bottom line: match the clean top rows (grid rows -1..5 = native rows 413..419)
# of every glyph against all 26 glyph templates and list the compatible letters.
import json, numpy as np
from PIL import Image
full = np.array(Image.open('results/image_bmp_flipped.png')) == 0
# native rows 412..419 from the first (clean) full-res sub-row of each native row
vis = np.array([full[5*y, 2::5][:637] for y in range(412, 420)])   # 8 rows: grid rows -2..5
d = json.load(open('results/glyph_lines.json'))
bms = {i: np.array(b, bool) for i, b in enumerate(d['bitmaps'])}
place = {0:1, 1:0, 2:0, 3:0, 4:0, 5:0, 6:0, 7:-1, 8:0, 9:-1, 10:2, 11:0, 12:-1, 13:0, 14:0, 15:-1, 16:0,
         17:0, 18:0, 19:0, 20:0, 21:0, 22:0, 23:0}
# synthesize the two glyphs that never occur in the visible text: plain |_| and dotted box
b17 = bms[17].copy(); b17[5:8, 4:7] = False; bms[24] = b17; place[24] = 0          # |_| (no dot)
b14 = bms[14].copy(); b14[4:7, 4:7] = True; bms[25] = b14; place[25] = 0            # box with dot
KEY = {19:'Y',6:'H',24:'Z',17:'I',3:'A',16:'J',21:'V',1:'E',14:'W',25:'F',20:'X',22:'G',8:'S',18:'B',
       5:'T',4:'C',11:'U',2:'D',10:'N',0:'R',7:'L',12:'P',9:'M',15:'Q',23:'K',13:'O'}
GRID_TOP = 2   # index of grid row 0 inside vis (vis row 0 = native 412 = grid row -2)
H, W = vis.shape
def fits(cls, x0):
    b = bms[cls]; top = GRID_TOP + place[cls]
    win = np.zeros((H, W), bool)
    for r in range(b.shape[0]):
        if 0 <= top + r < H:
            win[top + r, x0:x0 + b.shape[1]] = b[r]
    return win
# candidate glyph left edges: scan x0, keep (x0, class) whose visible part matches the image exactly inside its box
cands = []
for x0 in range(0, 360):
    for cls in bms:
        b = bms[cls]; w = b.shape[1]
        win = fits(cls, x0)[:, x0:x0 + w]
        img = vis[:, x0:x0 + w]
        if win.shape != img.shape: continue
        if (win == img).all() and win.any():
            # also require blank columns just left/right of the box
            l = vis[:, max(0, x0 - 1)] if x0 > 0 else np.zeros(H, bool)
            r = vis[:, x0 + w] if x0 + w < W else np.zeros(H, bool)
            if not l.any() and not r.any():
                cands.append((x0, cls))
from collections import defaultdict
byx = defaultdict(list)
for x0, cls in cands: byx[x0].append(cls)
# group overlapping candidates into glyph slots
slots = []
for x0 in sorted(byx):
    if slots and x0 - slots[-1][0] < 6: slots[-1][1].extend((x0, c) for c in byx[x0])
    else: slots.append([x0, [(x0, c) for c in byx[x0]]])
for s in slots:
    letters = sorted(set(KEY[c] for _, c in s[1]))
    print(f'x~{s[0]:3d}: compatible letters {"/".join(letters)}')
