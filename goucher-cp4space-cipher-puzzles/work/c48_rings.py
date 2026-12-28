"""Cipher 48 'Endoplasmic reticulum': one gap per ring, gap angle = letter.

The faint rings are concentric circles of radius 7k px (k = 3..38) about the image centre
(279.5, 279.5).  After a high-pass filter (green channel minus a sigma-4 Gaussian blur) the
rings are plain to see.  Each ring is an arc with ONE gap about 15 degrees wide.  The gap centres sit
on multiples of 360/26 degrees, so each ring is a letter, and six radii carry no ring at all
(word spaces).  Measuring the angle anticlockwise from east, letter = round(centre/(360/26)) - 6
(mod 26).  Reading from the innermost ring outwards gives
THE PASSWORD IS THE NUMBER OF CURVES.  There are 30 arcs (one per letter), so the password is 'thirty'.

Outputs: img/48_highpass.png, results/48_plain.txt
"""
import os, numpy as np
from PIL import Image
from scipy import ndimage
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
g = np.array(Image.open(B + '/src/cp4space/img/48_reticulum.jpg').convert('RGB')).astype(float)[..., 1]
hp = g - ndimage.gaussian_filter(g, 4)
Image.fromarray(((hp > 2.5) * 255).astype(np.uint8)).convert('1').save(B + '/img/48_highpass.png', optimize=True)

CY = CX = 279.5
NT = 2048
th = np.arange(NT) * 2 * np.pi / NT                      # anticlockwise from east (y axis points down)
U = 360 / 26
out, arcs = [], 0
for k in range(3, 39):
    rr = 7 * k + np.linspace(-1, 1, 5)[:, None]
    prof = ndimage.map_coordinates(hp, [CY - rr * np.sin(th), CX + rr * np.cos(th)], order=1).max(0)
    prof = ndimage.uniform_filter1d(prof, 9, mode='wrap')
    med = np.median(prof)
    if med < 1.0:                                         # no ring at this radius -> word space
        out.append(' '); continue
    low = prof < 0.4 * med
    st = int(np.argmin(low))                              # rotate so the array starts inside the arc
    lo = np.roll(low, -st)
    runs, i = [], 0
    while i < NT:
        if lo[i]:
            j = i
            while j < NT and lo[j]: j += 1
            runs.append((j - i, i)); i = j
        else:
            i += 1
    ln, i0 = max(runs)                                    # the gap = longest low run
    centre = ((i0 + ln / 2 + st) % NT) * 360 / NT
    out.append(chr(65 + (round(centre / U) - 6) % 26)); arcs += 1
plain = ''.join(out)
print(plain, '| arcs:', arcs)
open(B + '/results/48_plain.txt', 'w').write(plain + '\n(one arc per letter: %d curves -> password thirty)\n' % arcs)
