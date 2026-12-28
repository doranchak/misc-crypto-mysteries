"""Cipher 1 (Puzzle Hybridisation / "Jigcypher"): 336 shuffled jigsaw pieces of a photograph (St John's College,
Cambridge, seen from the Backs). Each piece carries one character of the ciphertext, drawn as a white Greek letter
at 50% opacity. src/wayback/01_jig-cypher.png is 3456x2016: a 24x14 array of 144-px cells, one piece per cell,
each with a 96x96 core (cell px 24..119) and tabs or blanks on its sides.

Method
1. Segmentation: a piece is the non-white region of its cell (the edges are not anti-aliased). Each side is
   classed as flat, tab or blank. There are 4 corners and 66 edge pieces, so 2(a+b)-4 = 70 and ab = 336 give a
   16 x 21 grid (21 flat top sides).
2. Edge fit: two pieces can be neighbours only if their masks, placed 96 px apart, tile the seam zone exactly,
   with no overlap and no gap. The tab shapes repeat, so shape alone is not enough. Among the pieces that fit,
   the score is the mean RGB difference across the cut, since the cut runs through one continuous photograph.
   In the final layout 318 of the 320 left-right neighbours, and all 315 top-bottom neighbours, are each
   other's best colour match.
3. Assembly: a beam search fills the 16x21 grid row by row from the top-left corner, keeping the border flags.
   The result has no overlaps and no holes, and the photograph is continuous.
4. Letters: the overlay opacity is alpha = (pixel - background) / (255 - background), with an 11-px median filter
   as the background. The letters were read by eye from enlarged tiles and alpha maps, and stored in
   src/ct/01.txt ('_' = blank piece, i.e. a space). This script compares that transcription with a
   leave-one-out template classifier as a consistency check: 327/336 agree. The 9 that differ are symbols with
   too few examples for a leave-one-out template: alpha (2), @ (1), and the faint '.' and ',' glyphs.
5. Cipher: a keyword substitution. The Greek alphabet alpha..omega, then digamma and koppa (26 symbols), stands
   for the alphabet keyed by JIGCYPHER (J I G C Y P H E R A B D F K L M N O Q S T U V W X Z). That is the reason
   for the "archaic British spelling": JIGCYPHER has nine distinct letters. The plaintext contains the keyword
   itself, enciphered as alpha..iota, and Goucher's e-mail address.
Writes img/01_jig_assembled.png and results/01_plain.txt.
"""
import os
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
im = np.array(Image.open(os.path.join(ROOT, 'src/wayback/01_jig-cypher.png')).convert('RGB'))
NR, NC, CELL, CORE = 14, 24, 144, 96

# ---------- 1. segmentation and side types
P, M = [], []
for r in range(NR):
    for c in range(NC):
        t = im[r*CELL:(r+1)*CELL, c*CELL:(c+1)*CELL]
        m = ~(t == 255).all(2)
        lab, n = ndimage.label(m)
        if n > 1:
            m = lab == (np.argmax(ndimage.sum(m, lab, range(1, n + 1))) + 1)
        P.append(t); M.append(ndimage.binary_fill_holes(m))
P = np.array(P); M = np.array(M); N = len(P)
Pf = P.astype(np.float32)

def sides(m):
    core = m[24:120, 24:120]
    tab = [m[:20].any(), m[:, 124:].any(), m[124:].any(), m[:, :20].any()]
    blank = [(~core[:8, 30:66]).sum() > 20, (~core[30:66, -8:]).sum() > 20,
             (~core[-8:, 30:66]).sum() > 20, (~core[30:66, :8]).sum() > 20]
    return ''.join('T' if t and not b else 'B' if b and not t else 'F' if not (t or b) else '?'
                   for t, b in zip(tab, blank))
S = [sides(m) for m in M]
nflat = [sum(s[k] == 'F' for s in S) for k in range(4)]
W, H = nflat[0], nflat[1]                     # flat tops = width, flat rights = height
print('flat sides T,R,B,L =', nflat, '-> grid', H, 'x', W)

# ---------- 2. pairwise fit (A left of B; vertical pairs via transposition)
def fit(M, Pf):
    A = M[:, 26:119, 98:143].reshape(N, -1).astype(np.float32)
    B = M[:, 26:119, 2:47].reshape(N, -1).astype(np.float32)
    shape = A @ B.T + (1 - A) @ (1 - B).T          # overlap + gap pixels in the seam zone
    np.fill_diagonal(shape, 1e9)
    D = np.full((N, N), np.inf, np.float32)
    for i in range(N):
        Ai, Pi = M[i, 20:124, 96:144], Pf[i, 20:124, 96:144]
        for j in np.where(shape[i] == 0)[0]:
            Bj, Pj = M[j, 20:124, 0:48], Pf[j, 20:124, 0:48]
            own = np.where(Ai, 1, np.where(Bj, 2, 0))
            col = np.where(Ai[..., None], Pi, Pj)
            hd = own[:, :-1] * own[:, 1:] == 2; vd = own[:-1] * own[1:] == 2
            d = np.concatenate([np.abs(col[:, :-1] - col[:, 1:]).sum(2)[hd], np.abs(col[:-1] - col[1:]).sum(2)[vd]])
            D[i, j] = d.mean()
    return D
DH = fit(M, Pf)
DV = fit(M.transpose(0, 2, 1), Pf.transpose(0, 2, 1, 3))
for nm, D in (('left-right', DH), ('top-bottom', DV)):
    bi = np.argmin(D, 1); bj = np.argmin(D, 0)
    print(nm, 'mutual best matches:', sum(np.isfinite(D[i, bi[i]]) and bj[bi[i]] == i for i in range(N)))

# ---------- 3. beam-search assembly
def allowed(p, r, c):
    need = [r == 0, c == W - 1, r == H - 1, c == 0]
    return all((S[p][k] == 'F') == need[k] for k in range(4))
states = [(0.0, [], frozenset())]
for pos in range(W * H):
    r, c = divmod(pos, W); new = []
    for sc, pl, used in states:
        for p in range(N):
            if p in used or not allowed(p, r, c): continue
            d = (DH[pl[-1], p] if c else 0) + (DV[pl[pos - W], p] if r else 0)
            if np.isfinite(d): new.append((sc + d, pl + [p], used | {p}))
    new.sort(key=lambda x: x[0]); states = new[:30]
layout = np.array(states[0][1]).reshape(H, W)
can = np.full((H * CORE + 48, W * CORE + 48, 3), 255, np.uint8); cnt = np.zeros(can.shape[:2], int)
for r in range(H):
    for c in range(W):
        p = layout[r, c]; y, x = r * CORE, c * CORE
        can[y:y+CELL, x:x+CELL][M[p]] = P[p][M[p]]; cnt[y:y+CELL, x:x+CELL] += M[p]
can = can[24:-24, 24:-24]
print('assembled: overlaps', int((cnt > 1).sum()), ' holes', int((cnt[24:-24, 24:-24] == 0).sum()))
Image.fromarray(can).resize((756, 576), Image.LANCZOS).quantize(128).save(os.path.join(ROOT, 'img/01_jig_assembled.png'), optimize=True)

# ---------- 4. letter overlay alpha maps + consistency check against the transcription
trans = [l.rstrip('\n') for l in open(os.path.join(ROOT, 'src/ct/01.txt'), encoding='utf-8') if l.strip()]
assert len(trans) == H and all(len(l) == W for l in trans)
AL = []
for r in range(H):
    for c in range(W):
        t = Pf[layout[r, c]][24:120, 24:120]
        bg = np.stack([ndimage.median_filter(t[..., k], size=11) for k in range(3)], 2)
        AL.append(np.clip(np.median((t - bg) / np.maximum(255 - bg, 20), 2) / 0.45, 0, 1)[12:84, 12:84])
AL = np.array(AL)
labels = [ch for l in trans for ch in l]
def ncc(a, b):
    best = -1
    aa = a[6:-6, 6:-6]; x = aa - aa.mean()
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            y = np.roll(np.roll(b, dy, 0), dx, 1)[6:-6, 6:-6]; y = y - y.mean()
            best = max(best, (x * y).sum() / np.sqrt((x * x).sum() * (y * y).sum() + 1e-9))
    return best
syms = sorted(set(labels) - {'_'})
agree = 0; bad = []
for i in range(N):
    scores = {}
    for s in syms:
        idx = [j for j in range(N) if labels[j] == s and j != i]
        if idx: scores[s] = ncc(AL[i], AL[idx].mean(0))
    best = max(scores, key=scores.get)
    guess = best if scores[best] > 0.3 else '_'
    agree += guess == labels[i]
    if guess != labels[i]: bad.append((divmod(i, W), labels[i], guess, round(scores[best], 2)))
print(f'leave-one-out classifier agrees with transcription on {agree}/{N} tiles; disagreements (row,col),read,auto,score:')
print(bad)

# ---------- 5. decrypt
GREEK = 'αβγδεζηθικλμνξοπρστυφχψωϝϙ'
KEYED = 'JIGCYPHER' + ''.join(ch for ch in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if ch not in 'JIGCYPHER')
key = dict(zip(GREEK, KEYED)); key.update({'_': ' ', ',': ',', '.': '.', '@': '@'})
plain = ''.join(key[ch] for ch in ''.join(trans))
print(plain)
open(os.path.join(ROOT, 'results/01_plain.txt'), 'w').write(plain + '\n(key: Greek alphabet + digamma + koppa = alphabet keyed by JIGCYPHER)\n')
