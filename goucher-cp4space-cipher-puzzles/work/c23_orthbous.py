"""Cipher 23 (Orthogonal boustrophedons): solved.

The picture (src/cp4space/img/23_orthbous.png, 554x831, same as the Wayback copy) is ONE long knot
drawn as a double line on a grid of 40 horizontal x 26 vertical channels:
  * it starts at the free end at the top left, runs along row 0 to the right, loops round to row 1,
    and so on in a horizontal boustrophedon through all 40 rows (passages 1..1040);
  * from the left end of row 39 it loops down into the bottom of column 0 and continues as a vertical
    boustrophedon (column 0 up, column 1 down, ...), ending at the bottom of column 25
    (passages 1041..2080).
So every one of the 1040 crossings is passed twice. Each crossing is drawn either H over V, V over H,
or unmarked (all four edges broken, no over/under shown).

Key observation: a crossing is marked exactly when one of its two passage numbers is PRIME (all 312
primes up to 2080; no crossing has two prime passages). Hence the password: the Sieve of
Eratosthenes. Walking along the strand and reading, at each prime passage, 1 = this passage goes
UNDER and 0 = OVER gives 312 bits = 39 bytes of 8-bit ASCII (MSB first):
    Well done. My password is eratosthenes.
Password: eratosthenes (oracle OK).

This script measures the channel centres, classifies every crossing from the edge pixels, writes
the 40x26 H/V/. matrix to src/ct/23.txt, checks the prime pattern, decodes, and draws
img/23_primes.png (red = prime passage on the row, blue = prime passage on the column).
"""
import os
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); B = HERE + '/..'
SRC = B + '/src/cp4space/img/23_orthbous.png'
img = Image.open(SRC).convert('L')
d = 255 - np.array(img).astype(int)

def runs(v):
    out, start = [], None
    for k, x in enumerate(v):
        if x > 128 and start is None: start = k
        if x <= 128 and start is not None: out.append((start + k - 1) / 2); start = None
    return out

# channel centres: midpoints of the two edges of each double line
ev = runs(d[23, :])                         # just under the top arches: 26 vertical channels
X = [(ev[k] + ev[k + 1]) / 2 for k in range(0, len(ev), 2)]
eh = runs(d[:, 34])                         # through a square column: arch over cols 0/1, then rows
eh = eh[2:]                                 # drop the arch at the top
Y = [(eh[k] + eh[k + 1]) / 2 for k in range(0, len(eh) - 1, 2)]
assert len(X) == 26 and len(Y) == 40, (len(X), len(Y))

R, C = len(Y), len(X)
G = []
for y in Y:
    row = ''
    for x in X:
        xi, yi = int(round(x)), int(round(y))
        h = d[yi - 6:yi + 7, xi - 1:xi + 1].max()     # horizontal edges drawn across the vertical channel?
        v = d[yi - 1:yi + 1, xi - 6:xi + 7].max()     # vertical edges drawn across the horizontal channel?
        row += 'H' if h > 128 >= v else 'V' if v > 128 >= h else '.' if max(h, v) <= 128 else '?'
    G.append(row)
assert all('?' not in r for r in G)
with open(B + '/src/ct/23.txt', 'w') as f:
    f.write('# Cipher 23 crossing matrix, 40 rows (top to bottom) x 26 columns (left to right), read by\n'
            '# work/c23_orthbous.py. H = horizontal strand over, V = vertical strand over, . = unmarked.\n')
    f.write('\n'.join(G) + '\n')

def isprime(n): return n > 1 and all(n % q for q in range(2, int(n ** .5) + 1))
Hpath = [(i, j) for i in range(R) for j in (range(C) if i % 2 == 0 else range(C - 1, -1, -1))]
Vpath = [(i, j) for j in range(C) for i in (range(R - 1, -1, -1) if j % 2 == 0 else range(R))]
strand = [('H', c) for c in Hpath] + [('V', c) for c in Vpath]     # passage n = index + 1

# check: marked <=> exactly one of the two passages is prime
pas = {}
for n, (s, c) in enumerate(strand, 1): pas.setdefault(c, []).append(n)
ok = all((G[i][j] != '.') == (sum(map(isprime, pas[(i, j)])) == 1) for (i, j) in pas)
print('marked crossings:', sum(r.count('H') + r.count('V') for r in G), '| primes <= 2080:',
      sum(map(isprime, range(1, 2081))), '| marked exactly at prime passages:', ok)

bits = ''.join('0' if G[i][j] == s else '1'                         # 1 = this passage goes under
               for n, (s, (i, j)) in enumerate(strand, 1) if isprime(n))
text = ''.join(chr(int(bits[k:k + 8], 2)) for k in range(0, len(bits), 8))
print(text)
open(B + '/results/23_plain.txt', 'w').write(text + '\n')

# illustration
im = img.convert('RGB'); dr = ImageDraw.Draw(im)
for n, (s, (i, j)) in enumerate(strand, 1):
    if isprime(n):
        x, y = X[j], Y[i]
        dr.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(220, 0, 0) if s == 'H' else (0, 60, 230))
os.makedirs(B + '/img', exist_ok=True)
im.save(B + '/img/23_primes.png')
