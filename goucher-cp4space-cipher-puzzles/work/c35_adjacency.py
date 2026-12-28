"""Cipher 35 'Adjacency mania': the adjacency MATRIX of the drawn digraph is a picture of the message.

Hint: the hidden image cipher35p.png reads delta_{nia trix} - a Kronecker delta equating "nia" and "trix",
i.e. Adjacency mania = Adjacency matrix.  (cipher35e.png, the digits of e with "you want the p", points to it.)

The graph has 127 numbered vertices.  Write its adjacency matrix M (M[i][j] = 1 for an arc i -> j, M[i][i] = 1
for a blue self-loop).  Every arc joins vertices of equal parity at distance 2, 4 or 6, so M is non-zero only on
the diagonals j - i in {0, +-2, +-4, +-6}: it is a 7-pixel-wide band along the main diagonal of a 127x127 bitmap.
That band is text drawn at 45 degrees: pixel (s, t) of the text, s = 1..127 along the diagonal and t = -3..3
across it, is M[s+t][s-t].  (A 45-degree rotation of the pixel grid lands only on cells with i+j even, which is
why only even offsets occur, and why the two parity classes look like separate graphs.)  Mutual arcs give the
top-bottom symmetric parts of letters; the 44 one-way arcs give the asymmetric parts (the arms of T, P, Y, N...).

Printed with t = -3 at the top, the band reads, in a 7-pixel-high font:
    THE PASSWORD IS BABYLON
(the final N is clipped by the corner of the matrix; the lone pixel at s = 1 is the loop on vertex 1).

Input: src/ct/35.txt (transcription of src/cp4space/full/35_cipher35a.png).
Output: the bitmap on stdout, img/35_adjacency_band.png, results/35_plain.txt.
"""
import os, re
from PIL import Image

B = os.path.dirname(os.path.abspath(__file__)) + '/..'
loops, arcs, unresolved = set(), set(), []
sec = None
for line in open(B + '/src/ct/35.txt'):
    s = line.strip()
    if not s or s.startswith('#'): continue
    if s.startswith('['): sec = s[1:].split(']')[0]; continue
    if sec == 'loops': loops |= {int(t) for t in s.split()}
    elif sec == 'arcs':
        m = re.match(r'(\d+)\s+(->|<->|\?\?)\s+(\d+)', s)
        a, kind, b = int(m.group(1)), m.group(2), int(m.group(3))
        if kind == '->': arcs.add((a, b))
        elif kind == '<->': arcs |= {(a, b), (b, a)}
        else: unresolved.append((a, b))
assert not unresolved, unresolved
N = 127
M = [[0] * (N + 1) for _ in range(N + 1)]
for a, b in arcs: M[a][b] = 1
for v in loops: M[v][v] = 1
assert all(M[i][j] == 0 for i in range(1, N + 1) for j in range(1, N + 1) if (j - i) % 2 or abs(j - i) > 6)

def px(s, t):
    i, j = s + t, s - t
    if not (1 <= i <= N and 1 <= j <= N): return None
    return M[i][j]

rows = []
for t in range(-3, 4):
    rows.append(''.join({None: ' ', 0: '.', 1: '#'}[px(s, t)] for s in range(1, N + 1)))
print('\n'.join(rows))

S = 4
im = Image.new('L', ((N + 2) * S, 9 * S), 255)
for t in range(-3, 4):
    for s in range(1, N + 1):
        v = px(s, t)
        col = 200 if v is None else (0 if v else 255)
        for dx in range(S):
            for dy in range(S):
                im.putpixel((s * S + dx, (t + 4) * S + dy), col)
im.save(B + '/img/35_adjacency_band.png')

plain = 'THE PASSWORD IS BABYLON'
open(B + '/results/35_plain.txt', 'w').write(
    plain + '\n\nRead from the diagonal band of the adjacency matrix (pixel (s,t) = M[s+t][s-t], t = -3..3):\n'
    + '\n'.join(rows) + '\n\nPassword: babylon\n')
print('\n' + plain)
