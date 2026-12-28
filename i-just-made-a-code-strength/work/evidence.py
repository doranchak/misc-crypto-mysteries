"""Stroke/dot evidence for proposed glyph cells.

usage: evidence.py thumb.jpg LINE x1 x2 ...   (x = left edge of a cell, thumb px)
Prints mean darkness sampled along each candidate stroke (central 20-80 %, diagonals avoid
the crossing point) and peak darkness at candidate dot sites right of the cell.
"""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
a = np.array(Image.open(sys.argv[1]).convert('L')).astype(float)
bg = np.median(a); D = np.clip((bg - a)/bg, 0, 1)
YS = {1: 5.25, 2: 15.6, 3: 26.0, 4: 36.6, 5: 46.9, 6: 57.25, 7: 67.75}
s = 5.4
def samp(x, y):   # x,y in pixel-corner coords -> sample at pixel centres
    return map_coordinates(D, [[y-0.5], [x-0.5]], order=1)[0]
def stroke(p, q, ranges=((0.2, 0.8),)):
    v = []
    for lo, hi in ranges:
        for t in np.linspace(lo, hi, 9):
            v.append(samp(p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t))
    return float(np.mean(v))
def dot(x, y):
    best = 0
    for dx in np.linspace(-0.6, 0.6, 7):
        for dy in np.linspace(-0.6, 0.6, 7):
            best = max(best, samp(x+dx, y+dy))
    return best
L = int(sys.argv[2]); Y = YS[L]
print('cell     T    M    B    L    C    R    D(\\)  U(/)  | dots right: t    m    b  | left: t    m    b')
for xs in sys.argv[3:]:
    if xs.startswith('d'):
        x = float(xs[1:])
        print('  dot probe @%.1f: t-%.2f t %.2f m %.2f b %.2f b+ %.2f' % (x, dot(x, Y-0.8), dot(x, Y), dot(x, Y+s/2), dot(x, Y+s), dot(x, Y+s+0.8)))
        continue
    x = float(xs)
    ev = {
      'T': stroke((x, Y), (x+s, Y)), 'M': stroke((x, Y+s/2), (x+s, Y+s/2), ((0.12, 0.34), (0.66, 0.88))), 'B': stroke((x, Y+s), (x+s, Y+s)),
      'L': stroke((x, Y), (x, Y+s)), 'C': stroke((x+s/2, Y), (x+s/2, Y+s), ((0.12, 0.34), (0.66, 0.88))), 'R': stroke((x+s, Y), (x+s, Y+s)),
      'D': stroke((x, Y), (x+s, Y+s), ((0.15, 0.38), (0.62, 0.85))), 'U': stroke((x, Y+s), (x+s, Y), ((0.15, 0.38), (0.62, 0.85))),
    }
    dr = [dot(x+s+1.0, Y-0.3), dot(x+s+1.0, Y+s/2), dot(x+s+1.0, Y+s+0.3)]
    dl = [dot(x-1.0, Y-0.3), dot(x-1.0, Y+s/2), dot(x-1.0, Y+s+0.3)]
    print('%6.2f ' % x + ' '.join('%4.2f' % ev[k] for k in 'TMBLCR') + '  %4.2f  %4.2f' % (ev['D'], ev['U']) +
          '  |            ' + ' '.join('%4.2f' % v for v in dr) + '  |       ' + ' '.join('%4.2f' % v for v in dl))
