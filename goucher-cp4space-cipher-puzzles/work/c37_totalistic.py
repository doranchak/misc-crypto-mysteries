"""Cipher 37 'Honeycomb II': 7-circle clusters, colour counts only ('totalistic'), read in a hex spiral.

1. Find every red/green/blue disc in totalistic.png (800x800) and put it on the hexagonal
   lattice (row pitch 13.25 px, column pitch 15.3 px, origin = the big black dot).
2. The white holes come in sizes 7, 14, 21, 28: the picture is tiled by 7-cell 'flowers'
   (a cell and its 6 neighbours).  Their centres form the super-lattice spanned by (1,2)
   and (-3,1) in axial coordinates; all 1764 discs fall into 252 complete coloured flowers,
   plus 43 all-white flowers (spaces; a few carry a printed punctuation mark).
3. Each coloured flower is one character, and only its colour COUNTS (nR, nG, nB) matter
   ('totalistic'); 28 different count triples occur.
4. Read the flowers in a hexagonal spiral out from the black dot: ring k (super-lattice hex
   distance k) is read anticlockwise starting one cell after the corner (0,-k).  Rings 0-9
   are full and ring 10 is about half full, which fixes the reading order.
5. The text is a simple substitution of the count triples.  The cribs THIS IS A ... and
   ... THE PASSWORD IS at the end gave the key below, and the message explains the system itself.

Outputs: src/ct/37.txt (the triples in reading order), results/37_plain.txt
"""
import os, math, numpy as np
from PIL import Image
from scipy import ndimage
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
a = np.array(Image.open(B + '/src/cp4space/full/37_totalistic.png').convert('RGB')).astype(int)
R, G, Bl = a[..., 0], a[..., 1], a[..., 2]
masks = {'R': (R > 200) & (G < 60) & (Bl < 60), 'G': (G > 200) & (R < 60) & (Bl < 60),
         'B': (Bl > 200) & (R < 60) & (G < 60), 'K': (R < 60) & (G < 60) & (Bl < 60)}
CY, CX, SP, W = 419.5, 412.5, 13.2522, 15.3        # black dot centre, row pitch, column pitch


def cell_of(y, x):                                   # pixel -> axial (q, r)
    r = round((y - CY) / SP); q2 = round(2 * (x - CX) / W)
    if (q2 - r) % 2: q2 += 1 if 2 * (x - CX) / W > q2 else -1
    return ((q2 - r) // 2, r)


cells = {}
for col in 'RGB':
    lab, n = ndimage.label(masks[col])
    for sl in ndimage.find_objects(lab):
        y = (sl[0].start + sl[0].stop - 1) / 2; x = (sl[1].start + sl[1].stop - 1) / 2
        cells[cell_of(y, x)] = col
print('discs:', len(cells))

V1, V2 = (1, 2), (-3, 1)
Mi = np.linalg.inv(np.array([V1, V2]).T.astype(float))
NB = [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1)]


def flower(c):                                       # axial cell -> super-lattice coords of its flower
    for dq, dr in NB:
        ab = Mi @ np.array((c[0] - dq, c[1] - dr), float)
        if np.allclose(ab, np.round(ab)):
            return tuple(int(v) for v in np.round(ab))


fl = {}
for c, col in cells.items():
    fl.setdefault(flower(c), []).append(col)
assert all(len(v) == 7 for v in fl.values()), 'every coloured flower must be complete'
cnt = {k: (v.count('R'), v.count('G'), v.count('B')) for k, v in fl.items()}
print('coloured flowers:', len(cnt), ' distinct count triples:', len(set(cnt.values())))

# punctuation glyphs printed inside white flowers (centre of each black glyph, by pixel)
punct = {')': (104, 473), '(': (197, 525), '.': (123, 434), ';': (545, 66.5), ',': (537, 533.5)}
P = {flower(cell_of(y, x)): ch for ch, (y, x) in punct.items()}
P.update({flower(cell_of(190, 671)): '.', flower(cell_of(693, 181)): '.'})


def dist(a_, b_): return max(abs(a_), abs(b_), abs(a_ - b_))


def ang(a_, b_):
    q = a_ * V1[0] + b_ * V2[0]; r = a_ * V1[1] + b_ * V2[1]
    return math.degrees(math.atan2(-r * math.sqrt(3) / 2, q + r / 2)) % 360


seq = []
for k in range(0, 11):
    ring = [(x, y) for x in range(-k, k + 1) for y in range(-k, k + 1) if dist(x, y) == k]
    a0 = ang(0, -k) if k else 0
    ring.sort(key=lambda c: (ang(*c) - a0) % 360)        # anticlockwise from the corner (0,-k)
    o = 1 % len(ring) if k else 0                          # ... starting one cell after it
    seq += ring[o:] + ring[:o]
last = max(i for i, c in enumerate(seq) if c in cnt)
seq = seq[1:last + 1]                                      # drop the black centre

KEY = {(1, 0, 6): 'I', (2, 4, 1): 'T', (0, 7, 0): 'H', (2, 3, 2): 'S', (0, 0, 7): 'A', (1, 4, 2): 'M',
       (1, 6, 0): 'O', (1, 5, 1): 'N', (1, 3, 3): 'L', (2, 0, 5): 'P', (0, 1, 6): 'B', (0, 4, 3): 'E',
       (0, 2, 5): 'C', (2, 5, 0): 'U', (2, 2, 3): 'R', (3, 1, 3): 'W', (0, 5, 2): 'F', (6, 0, 1): '7',
       (4, 3, 0): '3', (5, 2, 0): '6', (0, 3, 4): 'D', (0, 6, 1): 'G', (4, 0, 3): '0', (7, 0, 0): '9',
       (1, 1, 5): 'J', (2, 1, 4): 'Q', (3, 0, 4): 'V', (1, 2, 4): 'K'}
toks, plain = [], []
for c in seq:
    if c in cnt:
        toks.append('%d%d%d' % cnt[c]); plain.append(KEY[cnt[c]])
    else:
        ch = P.get(c, ' '); toks.append(ch if ch != ' ' else '_'); plain.append(ch if ch == ' ' else ch + ' ')
plain = ' '.join(''.join(plain).split())
import re
plain = re.sub(r' ([).,;])', r'\1', plain.replace('( ', '('))
open(B + '/src/ct/37.txt', 'w').write('# (nR nG nB) per 7-circle flower in spiral reading order; _ = white flower\n'
                                      + ' '.join(toks) + '\n')
open(B + '/results/37_plain.txt', 'w').write(plain + '\n')
print(plain)
