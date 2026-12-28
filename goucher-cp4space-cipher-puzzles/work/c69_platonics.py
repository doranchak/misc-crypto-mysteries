"""Cipher 69 (A void): Platonic solids -> pairs -> letters.

Each cell of the 8x23 grid (src/wayback/69_platonics.png) is a Platonic solid, recognised
here by its colour.  Number them by face count: tetrahedron 1, cube 2, octahedron 3,
dodecahedron 4, icosahedron 5.  Read the cells in pairs (r, c), left to right, top to bottom;
the value 5r + c (6..30) taken mod 26 is the letter (A=1).  E = 5 or 31 cannot occur:
'A void' (Perec's E-less novel), and the plaintext is itself an E-free lipogram:
WHAT IS THIS CRYPTOGRAM'S ORDINAL IN FRANCAIS, SUBSTITUTING FIRST TWO THIRDS WITH A
SIMILARLY SOUNDING PASTRY.  69 = soixante-neuf; soixante -> croissant: CROISSANTNEUF.
"""
import os
import numpy as np
from PIL import Image
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
a = np.array(Image.open(B + '/src/wayback/69_platonics.png').convert('RGB')).astype(int)
ref = {'T': (0, 255, 230), 'C': (40, 220, 80), 'O': (255, 150, 40), 'D': (240, 40, 240), 'I': (240, 230, 40)}
rows = []
for r in range(round(a.shape[0] / 80)):  # 23 rows
    row = ''
    for c in range(a.shape[1] // 80):
        cell = a[r * 80 + 5:r * 80 + 75, c * 80 + 5:c * 80 + 75].reshape(-1, 3)
        m = cell[(cell.max(1) - cell.min(1)) > 80].mean(0)
        row += min(ref, key=lambda k: sum((m[i] - ref[k][i]) ** 2 for i in range(3)))
    rows.append(row)
s = ''.join(rows)
transcribed = ''.join(l.strip() for l in open(B + '/src/ct/69.txt') if not l.startswith('#'))
assert s == transcribed, 'image read differs from src/ct/69.txt'
v = {k: i + 1 for i, k in enumerate('TCODI')}  # by number of faces: 4, 6, 8, 12, 20
plain = ''.join(chr(64 + (5 * v[s[i]] + v[s[i + 1]] - 1) % 26 + 1) for i in range(0, len(s), 2))
out = plain + '\n69 = soixante-neuf; first two thirds (soixante) -> croissant: CROISSANTNEUF\n'
print(out)
open(B + '/results/69_plain.txt', 'w').write(out)
