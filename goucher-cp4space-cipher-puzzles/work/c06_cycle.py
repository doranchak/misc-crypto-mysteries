"""Cipher 6 'Puzzling': Vigenere with a 24-letter key read along John Rickard's cycle in the 3x3x3 cube.

1. Alphabet: the 26 cubies of puzzling.jpg, taken in reading order, are A..Z (see c06_cubies.py; the hidden
   images decode with it).  Each cubie's colours give its position in the cube (W/Y, G/B, R/O opposite).
2. The hidden-image trail ends at Imre Leader's "More Introductory Problems, question 9" and Winkler's
   "Mathematical Mind-Benders" (whose cover shows the answer): a cycle in Z^3 whose three projections onto
   the xy, yz and zx planes are all trees (Lenstra's question; John Rickard's minimal example).  reim.jpg says
   "mind your peas and queues": leave out P and Q.  P = WOG and Q = YRB are opposite corners, so 24 cubies
   remain (the 26 minus P and Q; the centre is not a cubie).
3. Search: every Hamiltonian cycle through those 24 cells (face-adjacent steps) whose three projections are
   trees.  Read along such a cycle, the letters run B E G I N C D F J K M O R S U V W X Y Z H A L T:
   'BEGIN', the rest of the alphabet in order, then 'HALT'.  The words BEGIN and HALT fix the start and the
   direction.  (The half Gonville & Caius crest in the 27th slot of puzzling.jpg: Caius is pronounced 'keys'.)
4. That 24-letter string is the key of a plain Vigenere (A=0, p = c - k mod 26) over the 88-letter
   ciphertext:
   WELL DONE YOU SUCCESSFULLY CIRCUMNAVIGATED THE CUBE AND DISCOVERED THE KEY THE PASSWORD IS VAN DE VENTER
   (Oskar van Deventer, maker of Oskar's Cube, the maze puzzle behind Lenstra's question.)

Input: src/ct/06_hidden.txt (cubie transcription), src/ct/06.txt (ciphertext).
Output: results/06_plain.txt, img/06_cycle.png (the cycle drawn layer by layer).
"""
import os, itertools

B = os.path.dirname(os.path.abspath(__file__)) + '/..'
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
sec, data = None, {}
for line in open(B + '/src/ct/06_hidden.txt'):
    line = line.strip()
    if not line or line.startswith('#'): continue
    if line.startswith('['): sec = line[1:-1]; continue
    data[sec] = line.split()
V = {'W': (0, 1, 0), 'Y': (0, -1, 0), 'G': (0, 0, 1), 'B': (0, 0, -1), 'R': (1, 0, 0), 'O': (-1, 0, 0)}
POS = {A[i]: tuple(sum(V[ch][k] for ch in c) for k in range(3)) for i, c in enumerate(data['puzzling'])}
assert len(set(POS.values())) == 26 and (0, 0, 0) not in POS.values()
LET = {v: k for k, v in POS.items()}
ct = ''.join(ch for ch in open(B + '/src/ct/06.txt').read() if ch.isalpha())
assert len(ct) == 88

# the 24 cells: all cubies except P and Q
cells = [POS[c] for c in A if c not in 'PQ']
cellset = set(cells)
nbr = {v: [w for w in cells if sum(abs(a - b) for a, b in zip(v, w)) == 1] for v in cells}

def projections_are_trees(cyc):
    for drop in range(3):
        keep = [k for k in range(3) if k != drop]
        pr = lambda v: tuple(v[k] for k in keep)
        verts = {pr(v) for v in cyc}
        edges = set()
        for a, b in zip(cyc, cyc[1:] + cyc[:1]):
            pa, pb = pr(a), pr(b)
            if pa != pb: edges.add(frozenset((pa, pb)))
        if len(edges) != len(verts) - 1: return False
        seen, todo = set(), [next(iter(verts))]          # connected?
        adj = {u: [w for e in edges if u in e for w in e if w != u] for u in verts}
        while todo:
            u = todo.pop()
            if u in seen: continue
            seen.add(u); todo += adj[u]
        if seen != verts: return False
    return True

# enumerate Hamiltonian cycles (start at a fixed cell, each cycle found twice = both directions)
start = cells[0]; found = []
def dfs(path, used):
    if len(path) == 24:
        if start in nbr[path[-1]]: found.append(list(path))
        return
    for w in nbr[path[-1]]:
        if w not in used:
            used.add(w); path.append(w); dfs(path, used); path.pop(); used.discard(w)
dfs([start], {start})
trees = [c for c in found if projections_are_trees(c)]
print('Hamiltonian cycles on the 24 cells (directed):', len(found), '; with all three projections trees:', len(trees))

keys = set()
for cyc in trees:
    s = ''.join(LET[v] for v in cyc)
    for r in range(24):
        t = s[r:] + s[:r]
        if t.startswith('BEGIN') and t.endswith('HALT'): keys.add(t)
assert len(keys) == 1, keys
key = keys.pop()
print('cycle read from BEGIN to HALT:', key)

plain = ''.join(A[(A.index(c) - A.index(key[i % 24])) % 26] for i, c in enumerate(ct))
print(plain)
open(B + '/results/06_plain.txt', 'w').write(
    plain + '\n\nWELL DONE YOU SUCCESSFULLY CIRCUMNAVIGATED THE CUBE AND DISCOVERED THE KEY. '
    'THE PASSWORD IS VANDEVENTER.\n\n'
    'Key (24 letters, read along the cycle through all cubies except P and Q whose three projections are trees):\n'
    + key + '\nVigenere, A=0: plaintext = ciphertext - key (mod 26).\n\nPassword: vandeventer\n')

# small picture: the three horizontal layers of the cube (top = white face), cycle edges drawn in each layer,
# '^'/'v' marks a step to the layer above/below; P and Q (left out) in grey.
try:
    from PIL import Image, ImageDraw
    S, M = 60, 20
    im = Image.new('L', (3 * (3 * S + M) + M, 3 * S + 2 * M + 14), 255); d = ImageDraw.Draw(im)
    cyc = [POS[c] for c in key]
    for li, y in enumerate((1, 0, -1)):
        ox = M + li * (3 * S + M); oy = M + 14
        d.text((ox, 4), ['top layer (W)', 'middle layer', 'bottom layer (Y)'][li], fill=0)
        cen = lambda v: (ox + (v[0] + 1) * S + S // 2, oy + (v[2] + 1) * S + S // 2)   # x left->right, z back->front
        for x in (-1, 0, 1):
            for z in (-1, 0, 1):
                v = (x, y, z); cx, cy = cen(v)
                d.rectangle((cx - S // 2 + 2, cy - S // 2 + 2, cx + S // 2 - 2, cy + S // 2 - 2), outline=200)
        for a, b in zip(cyc, cyc[1:] + cyc[:1]):
            if a[1] == y and b[1] == y: d.line((*cen(a), *cen(b)), fill=0, width=3)
        for i, v in enumerate(cyc):
            if v[1] != y: continue
            cx, cy = cen(v)
            nb = [cyc[i - 1], cyc[(i + 1) % 24]]
            mark = ''.join('^' if w[1] > y else 'v' for w in nb if w[1] != y)
            d.ellipse((cx - 13, cy - 13, cx + 13, cy + 13), fill=255, outline=0)
            d.text((cx - 4, cy - 6), LET[v], fill=0)
            if mark: d.text((cx + 14, cy - 18), mark, fill=0)
        for c in 'PQ':
            v = POS[c]
            if v[1] == y:
                cx, cy = cen(v); d.text((cx - 4, cy - 6), c, fill=150)
    im.save(B + '/img/06_cycle.png')
except ImportError:
    pass
