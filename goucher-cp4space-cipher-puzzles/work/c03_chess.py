"""Cipher 3 (Chess cipher): 30x23 board of 26-px squares holding black chess pieces or nothing.

Method
1. Classify every square by template matching against seven exemplar squares taken from row 0
   (R Q P N K empty B). Each square is also tried mirrored left-right, because the odd rows are drawn
   mirrored (the knights there face right).
2. Read the board boustrophedon: even rows left to right, odd rows right to left. The knights' heads point
   towards the start of each line, which is what Scott W's deduction #1 was about.
3. Empty squares are word spaces; a double empty square ends a sentence. Every word then has an even number of
   pieces, so deduction #3 (odd lengths, not biliteral) was the false one. Each pair of pieces is one character:
   a 6x6 Polybius square with both coordinates in piece-value order P N B R Q K, filled A-Z then 0-9
   (PP=A, PN=B, ..., QN=Z, QB=0, ..., QK=3, KP=4, ...).
Writes src/ct/03.txt (board, K Q R B N P with '.' for empty and n for a mirrored knight) and results/03_plain.txt.
"""
import os
import numpy as np
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
im = np.array(Image.open(os.path.join(ROOT, 'src/cp4space/full/03_chesscipher.png')).convert('RGB')).astype(float)
R, C, S = 23, 30, 26

def tile(r, c, flip=False):
    t = im[r*S:(r+1)*S, c*S:(c+1)*S]
    return t[:, ::-1] if flip else t

def feat(t):
    gray = np.abs(t[:, :, 0] - t[:, :, 2]) < 30           # piece pixels are grey/black/white, squares are orange
    return np.concatenate([gray.ravel().astype(float), (gray * t.mean(2) / 255).ravel()])

EXEMPLARS = {'R': (0, 0), 'Q': (0, 1), 'P': (0, 2), 'N': (0, 4), 'K': (0, 5), '.': (0, 8), 'B': (0, 11)}
TPL = {k: feat(tile(*v)) for k, v in EXEMPLARS.items()}

board = []
for r in range(R):
    row = ''
    for c in range(C):
        best = None
        for flip in (False, True):
            f = feat(tile(r, c, flip))
            for k, v in TPL.items():
                d = np.abs(f - v).sum()
                if best is None or d < best[0]:
                    best = (d, k, flip)
        d, k, flip = best
        assert d < 20, (r, c, d)
        row += 'n' if (k == 'N' and flip) else k
    board.append(row)
open(os.path.join(ROOT, 'src/ct/03.txt'), 'w').write('\n'.join(board) + '\n')

line = ''.join(row if i % 2 == 0 else row[::-1] for i, row in enumerate(board)).upper()
ORDER = 'PNBRQK'
ALPHA = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
def dec_pair(p):
    return ALPHA[6 * ORDER.index(p[0]) + ORDER.index(p[1])]

words = line.split('.')
assert all(len(w) % 2 == 0 for w in words), 'odd-length word'
out = []
for w in words:
    out.append(''.join(dec_pair(w[i:i+2]) for i in range(0, len(w), 2)) if w else '|')
plain = ' '.join(out).replace(' | ', '. ')
print('board:'); print('\n'.join(board))
print('word lengths (pieces):', [len(w) for w in words])
print(plain)
open(os.path.join(ROOT, 'results/03_plain.txt'), 'w').write(plain + '\n')
