"""Checks for the pangram reading.
1. word breaks: horizontal gaps between neighbouring glyph boxes on each line
2. letter repeats: every repeated plaintext letter should reuse one glyph shape.
   Shape similarity = IoU of the glyph masks after scaling each to a 40x40 box (aspect kept).
usage: python3.11 -I work/check_reading.py <folder>"""
import sys, os, json
import numpy as np
from PIL import Image
root = sys.argv[1]
spec = json.load(open(os.path.join(root, 'results/glyphs_with_files.json')))
G = [g for g in spec['glyphs'] if g.get('kind') is None]
out = []
# 1. gaps
for line in (1, 2, 3, 4):
    gl = [g for g in G if g['line'] == line]
    gaps = []
    for a, b in zip(gl, gl[1:]):
        gaps.append((a['letter'] + b['letter'], b['box'][0] - a['box'][2], a['word'] != b['word']))
    out.append('line %d gaps: ' % line + ' '.join('%s:%d%s' % (p, d, '|' if w else '') for p, d, w in gaps))
intra = [d for l in (1, 2, 3, 4) for a, b in zip([g for g in G if g['line'] == l], [g for g in G if g['line'] == l][1:]) if a['word'] == b['word'] for d in [b['box'][0] - a['box'][2]]]
inter = [d for l in (1, 2, 3, 4) for a, b in zip([g for g in G if g['line'] == l], [g for g in G if g['line'] == l][1:]) if a['word'] != b['word'] for d in [b['box'][0] - a['box'][2]]]
out.append('inside-word gaps max %d px; between-word gaps min %d px' % (max(intra), min(inter)))
words = []
for g in G:
    if not words or words[-1][0] != g['word']: words.append([g['word'], ''])
    words[-1][1] += g['letter']
out.append('words: ' + ' '.join(w for _, w in words) + '   lengths ' + ','.join(str(len(w)) for _, w in words))
# 2. shapes
def norm(g):
    a = np.array(Image.open(os.path.join(root, g['file'])))[..., 3] > 100
    ys, xs = np.nonzero(a); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = a.shape; s = 40 / max(h, w)
    im = Image.fromarray((a * 255).astype(np.uint8)).resize((max(1, round(w * s)), max(1, round(h * s))))
    c = np.zeros((40, 40), bool); b = np.array(im) > 127
    c[(40 - b.shape[0]) // 2:(40 - b.shape[0]) // 2 + b.shape[0], (40 - b.shape[1]) // 2:(40 - b.shape[1]) // 2 + b.shape[1]] = b
    return c
M = [norm(g) for g in G]
def iou(a, b): return (a & b).sum() / max((a | b).sum(), 1)
S = np.array([[iou(a, b) for b in M] for a in M])
letters = [g['letter'].lower() for g in G]
out.append('repeated letters (best other-letter match shown for comparison):')
for L in sorted(set(letters)):
    idx = [i for i, x in enumerate(letters) if x == L]
    if len(idx) < 2: continue
    same = [S[i, j] for i in idx for j in idx if i < j]
    other = max(S[i, j] for i in idx for j in range(len(G)) if letters[j] != L)
    out.append('  %s x%d: same-letter IoU %s | best IoU with any other letter %.2f' % (L, len(idx), ' '.join('%.2f' % v for v in same), other))
open(os.path.join(root, 'results/check_reading.txt'), 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
