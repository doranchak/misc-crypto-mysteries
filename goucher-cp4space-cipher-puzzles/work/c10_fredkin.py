"""Cipher 10 '2013': undo one generation of Fredkin's parity rule B1357/S02468.

The 61x33 matrix (1 = black) is a picture T after ONE generation of the linear cellular
automaton B1357/S02468, where each new cell is the XOR of the 9 cells of its 3x3 block
('By golly' = Golly; running a CA backwards 'looks difficult').  The rule is linear over GF(2),
so L^(2^k) T = XOR of 9 copies of T shifted by 2^k in the 8 king directions and 0.  Running the
given pattern 63 more generations therefore gives L^64(T): nine copies of T, which do not
overlap because T is smaller than 64x64.  The central copy, in the original position, is the plaintext.
(This is what Goucher's solvers' page describes.  Solving the 2013x2013 'Lights Out' system
over GF(2) with the 3x3 neighbourhood gives the same T.)  We check that one generation of T
reproduces the ciphertext exactly.

The picture reads HAPPY NEW / YEAR MMXIII / THE PASSWORD / IS EDFREDKIN.
Output: img/10_fredkin_plain.png, results/10_plain.txt
"""
import os, re, numpy as np
from PIL import Image
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
t = open(B + '/src/puzzles/10.txt').read().split('=== COMMENTS')[0]
rows = re.findall(r'^[01]{61}$', t, re.M)
M = np.array([[int(c) for c in r] for r in rows], dtype=np.uint8)
H, W = M.shape; assert (H, W) == (33, 61)


def gen(X):                                      # B1357/S02468 = parity of the 3x3 block
    Y = np.zeros_like(X)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            Y ^= np.roll(np.roll(X, dy, 0), dx, 1)
    return Y


P = 80                                           # margin; the pattern grows by 63 cells each way
X = np.pad(M, P)
for _ in range(63):
    X = gen(X)
T = X[P - 1:P + H + 1, P - 1:P + W + 1]          # central copy (one cell of margin)
assert np.array_equal(gen(np.pad(T, 2))[3:3 + H, 3:3 + W], M), 'one generation of T must give the ciphertext'
assert not gen(np.pad(T, 2))[[0, 1, -2, -1]].any()
txt = '\n'.join(''.join('#' if v else ' ' for v in r).rstrip() for r in T)
print(txt)
open(B + '/results/10_plain.txt', 'w').write(txt + '\n\nHAPPY NEW YEAR MMXIII THE PASSWORD IS EDFREDKIN\n')
Image.fromarray(((1 - T) * 255).astype(np.uint8)).resize((T.shape[1] * 6, T.shape[0] * 6), Image.NEAREST) \
    .save(B + '/img/10_fredkin_plain.png')
