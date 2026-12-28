"""Cipher 52 "Tetragrammaton": Babylonian (sexagesimal) numerals giving the latitude/longitude of
four places named after polygons; the four missing numerals, read through the A-L legend, spell the password.

Every cell holds one base-60 digit drawn with the Wikimedia "Babylonian numerals.svg" glyphs
(src/ref/52_babylonian_numerals_wikimedia.svg). This script identifies each glyph by template matching
against that chart (bilinear-resized IoU). Each row is a 4-place sexagesimal number
  [sixties of degrees ; degrees ; minutes ; seconds]   ("N" = latitude north, "W" = longitude west).
  triangle  N 50 43 13, W 1 53 05   -> "The Triangle", Bournemouth
  square    N 51 03 43, W 1 18 52   -> "The Square", Winchester
  hexagon   N 51 34 08, W 0 09 22   (north London)
  pentagon  N ?? ?? 15, W 1;?? ?? 21 (W = 60+x degrees) -> The Pentagon, Arlington VA, 38 52 15 N 77 03 18/21 W
So the missing digits are 38, 52 (N) and 17, 03 (W, since 77 = 1*60+17). The legend gives
A=3 B=38 C=24 D=45 E=52 F=11 G=1 H=8 I=25 J=13 K=12 L=17, so in reading order 38 52 17 03 = B E L A.
Password "bela" (accepted by the oracle). rsvg-convert is needed to rasterise the reference chart.
"""
import os, subprocess, tempfile
import numpy as np
from PIL import Image

B = os.path.dirname(os.path.abspath(__file__)) + '/..'
IMG = B + '/src/cp4space/img/52_north-west.png'
SVG = B + '/src/ref/52_babylonian_numerals_wikimedia.svg'

png = tempfile.mktemp(suffix='.png')
subprocess.run(['rsvg-convert', '-w', '2418', '-b', 'white', SVG, '-o', png], check=True)
chart = np.array(Image.open(png).convert('L')) < 128
os.remove(png)
# glyph columns/rows of the chart at width 2418 (column c, row r -> 10c+r+1, row 9 -> 10(c+1))
COLX = [(92, 180), (422, 547), (789, 943), (1184, 1353), (1595, 1796), (2038, 2248)]
ROWY = [(72, 175), (204, 307), (336, 439), (466, 572), (600, 704), (731, 837), (865, 969), (997, 1102), (1128, 1242), (1263, 1365)]


def crop(b):
    ys, xs = np.nonzero(b)
    return b[ys.min():ys.max()+1, xs.min():xs.max()+1]


T = {}
for c, (x0, x1) in enumerate(COLX):
    for r, (y0, y1) in enumerate(ROWY):
        n = 10*c + r + 1 if r < 9 else 10*(c+1)
        if n <= 59:
            T[n] = crop(chart[y0-5:y1+5, x0-5:x1+5])


def ident(b):
    """best-matching numeral 1..59 for a binary glyph crop (0 if empty / placeholder dot)"""
    if b.sum() < 20:
        return 0
    g = crop(b); h, w = g.shape
    best = None
    for n, t in T.items():
        tt = np.array(Image.fromarray((t*255).astype(np.uint8)).resize((w, h), Image.BILINEAR)) > 100
        s = (g & tt).sum() / (g | tt).sum() - 0.5*abs(np.log((t.shape[1]/t.shape[0])/(w/h)))
        if best is None or s > best[0]:
            best = (s, n)
    return best[1]


im = np.array(Image.open(IMG).convert('L')) < 128
RB = [(18, 61), (61, 104), (109, 152), (152, 195), (200, 243), (243, 286), (291, 334), (334, 377)]
CB = [(71, 156), (156, 241), (241, 326), (326, 411)]
NAMES = ['triangle N', 'triangle W', 'square N', 'square W', 'pentagon N', 'pentagon W', 'hexagon N', 'hexagon W']
grid = {}
for (y0, y1), nm in zip(RB, NAMES):
    row = []
    for (x0, x1) in CB:
        c = im[y0+3:y1-2, x0+3:x1-2]
        row.append('??' if nm.startswith('pentagon') and 20 <= c.sum() < 100 else ident(c))  # grey '???' boxes
    grid[nm] = row
    print('%-11s' % nm, row)

LEG = {'A': (404, 440, 45, 80), 'B': (404, 440, 118, 182), 'C': (404, 440, 228, 286), 'D': (402, 440, 326, 400),
       'E': (447, 486, 4, 80), 'F': (447, 486, 138, 177), 'G': (447, 486, 248, 272), 'H': (447, 486, 350, 388),
       'I': (489, 530, 22, 82), 'J': (489, 530, 132, 182), 'K': (489, 530, 238, 283), 'L': (489, 530, 346, 396)}
legend = {k: ident(im[y0:y1, x0:x1]) for k, (y0, y1, x0, x1) in LEG.items()}
print('legend', legend)


def dms(row):
    return '%d deg %02d\' %02d"' % (60*row[0]+row[1], row[2], row[3])


for p in ('triangle', 'square', 'hexagon'):
    print('%-9s %s N, %s W' % (p, dms(grid[p+' N']), dms(grid[p+' W'])))
# The Pentagon (Wikipedia: 38 52 15 N, 77 03 18 W; the cipher's visible seconds are 15 and 21)
missing = [38, 52, 77 - 60, 3]  # N degrees, N minutes, W degrees (after the 1*60), W minutes
inv = {v: k for k, v in legend.items()}
pw = ''.join(inv[m] for m in missing).lower()
print('missing', missing, '->', pw)
out = ('Cipher 52 Tetragrammaton\n'
       'triangle %s N %s W (The Triangle, Bournemouth); square %s N %s W (The Square, Winchester); hexagon %s N %s W\n'
       'pentagon = The Pentagon 38 52 15 N, 77 03 21 W -> missing numerals 38 52 / 17 03 -> legend B E L A\n'
       'PASSWORD: %s\n') % (dms(grid['triangle N']), dms(grid['triangle W']), dms(grid['square N']), dms(grid['square W']),
                             dms(grid['hexagon N']), dms(grid['hexagon W']), pw)
open(B + '/results/52_plain.txt', 'w').write(out)
print(out)
