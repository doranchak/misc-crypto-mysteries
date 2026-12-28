"""Cipher 20: 20x20 red/blue dots -> bits; read along an Ulam spiral; decode as UTF-8."""
import sys, os, numpy as np
from PIL import Image
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
im = np.array(Image.open(B+'/src/cp4space/img/20_utf8.png').convert('RGB')).astype(int)
H, W, _ = im.shape
n = 24; g = np.zeros((n, n), int)
for r in range(n):
    for c in range(n):
        y = int((r+0.5)*H/n); x = int((c+0.5)*W/n); p = im[y, x]
        g[r, c] = 1 if p[0] > p[2] else 0
open(B+'/src/ct/20.txt', 'w').write('\n'.join(''.join('R' if v else 'B' for v in row) for row in g)+'\n')
def spiral(n, start, dirs):
    r, c = start; seen = [(r, c)]; step = 1; d = 0
    while len(seen) < n*n:
        for _ in range(2):
            dr, dc = dirs[d % 4]
            for _ in range(step):
                r += dr; c += dc
                if 0 <= r < n and 0 <= c < n: seen.append((r, c))
            d += 1
        step += 1
    return seen[:n*n]
res = []
D = [(0, 1), (-1, 0), (0, -1), (1, 0)]
for start in [(11, 11), (11, 12), (12, 11), (12, 12)]:
    for rot in range(4):
        for refl in (1, -1):
            dirs = [(dr, dc*refl) for dr, dc in D[rot:]+D[:rot]]
            path = spiral(n, start, dirs)
            for inv in (0, 1):
                bits = ''.join(str(g[r, c] ^ inv) for r, c in path)
                for rev in (0, 1):
                    b = bits[::-1] if rev else bits
                    by = bytes(int(b[i:i+8], 2) for i in range(0, n*n, 8))
                    pr = sum(32 <= x < 127 for x in by)
                    res.append((pr, start, rot, refl, inv, rev, by))
res.sort(key=lambda x: -x[0])
for r in res[:3]: print(r[:6], r[6][:60])
best = res[0]; print(best[6].decode('utf-8', 'replace'))
open(B+'/results/20_plain.txt', 'w').write(best[6].decode('utf-8', 'replace')+'\n')
