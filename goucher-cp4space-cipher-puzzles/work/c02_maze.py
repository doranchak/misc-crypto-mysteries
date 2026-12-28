"""Cipher 2 (Labyrinth / maze cipher): a 26x26 grid of letters with hand-drawn maze walls between them.
Entrance arrow at the bottom-left cell (row 25, col 0), exit arrow at the top-right cell (row 0, col 25).

Method
1. Letters: each grid cell holds one connected glyph component. The glyphs are clustered without labels
   (greedy clustering, then two nearest-mean passes). The script checks that every cluster (28: Y splits into 3)
   holds a single letter of the transcription in src/ct/02.txt. Every letter A-Z occurs exactly 26 times.
2. Walls: delete the glyph components, thicken what is left (the walls) by 3 px, and join two neighbouring
   cells when the straight segment between their letter centres crosses no wall.
3. A breadth-first search gives the shortest route from the entrance to the exit: 125 cells. Their letters
   are the ciphertext (Goucher: "the shortest route gives the desired sequence of ciphertext").
4. The ciphertext is a simple substitution, and in fact an affine cipher, C = 5P + 13 (mod 26)
   (A=0). The plaintext also says "again ... monoalphabetic substitution", which fits cipher 1.
Writes src/ct/02.txt (grid), src/ct/02_path.txt (path ciphertext), results/02_plain.txt, img/02_maze_path.png.
"""
import os
from collections import deque, Counter
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SRC = os.path.join(ROOT, 'src/cp4space/full/02_mazecipher.png')
GRID = """GNIEAMFQLLIOLKXGTYSPTJTFDD WOWBGQDPFXDQBEOUTNXWQHEEDQ JQITSYYVNSIBERVJUHITLPVHXE BQDDLYCAYCQFIOUOKCENJPHURA
SONVXOWKUAIOHPVOQHGQVZYOZH IBWAAYLGGPDYSECUVZTQDMUHPJ VQDGKFNMSGRTSTWZEJIBGLIZGU WXOKWNYSVYJPZBWNOHUUNIMGVY
EETJIVYDLGNRBKYNRXKLAATCQK CLDQSMWXDJCCZDQNXXUZCRPRNP GMCLYDPLDDMTECDAQHMUQGIXYD RWCBRKFSHPJHAXDNMZDJRKATTX
EPLCGPXDUWYTCEAOIWSSZQGKZQ UFOPKSJMMMFHZJHWZGUEQKCICT LVBJRXKGJRBMYVREEODICLKXSW XYKQKWNSHEBXZJGHQTJESBSNKA
GVZNTTFCYAPUBSVZXGIOKKPCJX DPVFAFVNHAFBIZEBSWJNAQMIVC VLPYPMUHVXUELEUVPTIRDRMTWU ANFZHAOZHBWJEBLBTTCVSWORFV
FXWZREFJRKRHKTUAZAOISRIOPX SKXVXFQAKWHUEFVBMJOMOZUHZC LKHONQAYZGBTNQRUHJBLJLFLFM AYBXWWLAMTCRNZFNGMPJOMIMBS
IPGLBOMPCMYURYFLDGLIFFUCCW NRNBAOWSRPIFYRSGJHFYKVMSEZ""".split()
N = 26
open(os.path.join(ROOT, 'src/ct/02.txt'), 'w').write('\n'.join(GRID) + '\n')
assert all(v == N for v in Counter(''.join(GRID)).values())

img = np.array(Image.open(SRC).convert('L'))
b = img < 128
lab, _ = ndimage.label(b)
objs = ndimage.find_objects(lab)
X0, Y0, SX, SY = 144, 92, 85.9, 76.4            # approximate centre of cell (0,0) and the cell pitch, in px
cells = {}
for i, sl in enumerate(objs):
    h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
    if 8 < h < 60 and w < 60:
        yc, xc = (sl[0].start + sl[0].stop) / 2, (sl[1].start + sl[1].stop) / 2
        r, c = round((yc - Y0) / SY), round((xc - X0) / SX)
        if 0 <= r < N and 0 <= c < N and h * w > cells.get((r, c), (0, 0, 0, 0))[0]:
            cells[(r, c)] = (h * w, i + 1, yc, xc)
assert len(cells) == N * N
cen = {k: (v[2], v[3]) for k, v in cells.items()}
glyph_mask = np.isin(lab, [v[1] for v in cells.values()])

# --- 1. unsupervised glyph clustering, checked against the transcription
G = {}
for k, (_, i, yc, xc) in cells.items():
    y0, x0 = int(round(yc)) - 25, int(round(xc)) - 25
    G[k] = (lab[y0:y0+50, x0:x0+50] == i).astype(float)
def gdist(a, t):
    return min(np.abs(np.roll(np.roll(a, dy, 0), dx, 1) - t).sum() for dy in range(-2, 3) for dx in range(-2, 3))
reps, cl = [], {}
for k in sorted(G):
    d = [gdist(G[k], G[r]) for r in reps]
    if d and min(d) < 180: cl[k] = int(np.argmin(d))
    else: reps.append(k); cl[k] = len(reps) - 1
for _ in range(2):                                   # nearest-mean refinement
    means = {j: np.mean([G[k] for k in G if cl[k] == j], axis=0) for j in set(cl.values())}
    cl = {k: min(means, key=lambda j: gdist(G[k], means[j])) for k in G}
pairs = Counter((cl[(r, c)], GRID[r][c]) for r in range(N) for c in range(N))
conflicts = [(j, L) for (j, L) in pairs if any(j2 == j and L2 != L for (j2, L2) in pairs)]
print('glyph clusters:', len(set(cl.values())), ' cluster/letter conflicts with transcription:', len(conflicts))

# --- 2. walls -> adjacency
wall = ndimage.binary_dilation(b & ~glyph_mask, iterations=3)
def blocked(a, c):
    (y1, x1), (y2, x2) = cen[a], cen[c]
    return any(wall[int(round(y1 + (y2 - y1) * t)), int(round(x1 + (x2 - x1) * t))] for t in np.linspace(0.2, 0.8, 100))
adj = {(r, c): [] for r in range(N) for c in range(N)}
for r in range(N):
    for c in range(N):
        for r2, c2 in ((r, c + 1), (r + 1, c)):
            if r2 < N and c2 < N and not blocked((r, c), (r2, c2)):
                adj[(r, c)].append((r2, c2)); adj[(r2, c2)].append((r, c))

# --- 3. BFS shortest path
start, goal = (N - 1, 0), (0, N - 1)
prev = {start: None}; dq = deque([start])
while dq:
    u = dq.popleft()
    for v in adj[u]:
        if v not in prev: prev[v] = u; dq.append(v)
path, u = [], goal
while u is not None: path.append(u); u = prev[u]
path.reverse()
ct = ''.join(GRID[r][c] for r, c in path)
print('path length', len(path)); print('CT', ct)
open(os.path.join(ROOT, 'src/ct/02_path.txt'), 'w').write(ct + '\n')

# --- 4. affine decryption, C = 5P + 13
inv5 = pow(5, -1, 26)
pt = ''.join(chr((inv5 * (ord(ch) - 65 - 13)) % 26 + 65) for ch in ct)
print('PT', pt)
open(os.path.join(ROOT, 'results/02_plain.txt'), 'w').write(pt + '\n'
    + 'AGAIN I HAVE CHOSEN TO USE A MONOALPHABETIC SUBSTITUTION CIPHER. TO MINIMISE THE USE OF FREQUENCY ANALYSIS, '
      'I HAVE USED EACH LETTER EQUALLY FREQUENTLY.\n(key: affine C = 5P + 13 mod 26)\n')

# small overlay picture of the route
sc = 0.35
ov = Image.open(SRC).convert('RGB').resize((int(img.shape[1] * sc), int(img.shape[0] * sc)))
d = ImageDraw.Draw(ov)
d.line([(cen[p][1] * sc, cen[p][0] * sc) for p in path], fill=(220, 0, 0), width=4)
ov.quantize(8).save(os.path.join(ROOT, 'img/02_maze_path.png'), optimize=True)
