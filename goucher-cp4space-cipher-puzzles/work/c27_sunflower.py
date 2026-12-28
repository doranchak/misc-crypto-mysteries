"""Cipher 27 'Sunflower' (cp4space, April 2013).

The picture is a sunflower head whose seeds sit on a Vogel / phyllotaxis spiral:
seed n (n = 1, 2, 3, ...) is at radius c*sqrt(n) and angle n * golden angle
(pi*(3 - sqrt 5)) around the centre.  Each seed is drawn either dark or light.
Method:
  1. find the seed discs with a Hough circle transform (central part of the head);
  2. fit centre, scale c, rotation and handedness of the Vogel spiral to them;
  3. walk the spiral from the centre outwards and read seed n as bit 1 if dark,
     0 if light.  Seeds 1..216 are visible (seed 217 onwards is hidden by petals);
  4. 216 bits = 27 bytes, read 8 bits at a time, most significant bit first, as ASCII.
The bytes give the password sentence.  (The post said the message was hidden
"dubiously" / "legitimately" - the seed order is the 'legitimate' phyllotaxis order.)
Output: results/27_plain.txt
"""
import os, numpy as np, cv2
from scipy.spatial import cKDTree
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
im = cv2.imread(B + '/src/cp4space/full/27_sunflower.png')
g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
GA = np.pi * (3 - np.sqrt(5))

# 1. seed discs in the middle of the head
x0, y0 = 190, 180
sub = g[y0:560, x0:570]
c = cv2.HoughCircles(cv2.GaussianBlur(sub, (5, 5), 1.2), cv2.HOUGH_GRADIENT, dp=1, minDist=14,
                     param1=60, param2=8, minRadius=8, maxRadius=13)[0]
pts = np.array([(x + x0, y + y0) for x, y, r in c]); T = cKDTree(pts)

def pred(cx, cy, k, th, s, N):
    n = np.arange(1, N + 1)
    return np.c_[cx + k * np.sqrt(n) * np.cos(s * n * GA + th), cy + k * np.sqrt(n) * np.sin(s * n * GA + th)]
def cost(p, N):
    d, _ = T.query(pred(*p, N)); return (np.minimum(d, 6) ** 2).mean()

# 2. coarse grid then random-walk refinement of (cx, cy, c, theta) for each handedness
best = None
for s in (1, -1):
    for k in np.arange(9.0, 13.01, 0.25):
        for th in np.linspace(0, 2 * np.pi, 72, endpoint=False):
            for cx in (378, 381, 384):
                for cy in (375, 378, 381):
                    v = cost((cx, cy, k, th, s), 150)
                    if best is None or v < best[0]: best = (v, [cx, cy, k, th, s])
p = best[1]; rng = np.random.default_rng(0); step = [1, 1, 0.1, 0.02]
for it in range(600):
    i = rng.integers(4); q = p.copy(); q[i] += rng.normal() * step[i]
    if cost(tuple(q), 200) < cost(tuple(p), 200): p = q
print('spiral fit: centre (%.1f, %.1f)  c=%.3f  theta=%.3f  hand=%+d' % tuple(p))

# 3. brightness of seeds 1..216, dark = 1
N = 216
v = []
for x, y in pred(*p, N):
    xi, yi = int(round(x)), int(round(y))
    v.append(g[yi - 3:yi + 4, xi - 3:xi + 4].mean())
v = np.array(v)
thr = (np.sort(v)[:N // 2].mean() + np.sort(v)[N // 2:].mean()) / 2   # midpoint of the two levels
bits = ''.join('1' if b < thr else '0' for b in v)
print('dark/light levels: %.0f / %.0f' % (v[v < thr].mean(), v[v >= thr].mean()))

# 4. 8-bit ASCII, MSB first
msg = ''.join(chr(int(bits[i:i + 8], 2)) for i in range(0, N, 8))
print(bits); print(msg)
open(B + '/results/27_plain.txt', 'w').write(
    'Cipher 27 (Sunflower): seeds read along the Vogel spiral from the centre, dark=1 light=0, 8-bit ASCII\n'
    + bits + '\n' + msg + '\n')
