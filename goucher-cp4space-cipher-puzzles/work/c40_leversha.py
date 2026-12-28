"""Cipher 40 "Leversha's paradise": seven drawings of the same triangle ABC; the blue-ringed points are letters
in the standard triangle notation (as in Leversha's "The Geometry of the Triangle"):
  A, B, C vertices; D, E, F feet of the altitudes from A, B, C; G centroid; H orthocentre; I incentre;
  O circumcentre; S Spieker centre (incentre of the medial triangle); T nine-point centre.
A double ring counts the letter twice. Each panel holds exactly three letters; read panel by panel (the
letters inside a panel are unordered) they give THE / ACC / ESS / COD / EIS / GOT / HIC =
"THE ACCESS CODE IS GOTHIC". Password "gothic" (accepted by the oracle).

The script finds the blue rings (src/cp4space/full/40_cipher40.png), sizes them (single ~11 px, double ~20 px),
computes all the named points of each panel's triangle (vertices measured from the drawing) and names each
ring by the nearest point (all matches are within 1 px).
"""
import os
import numpy as np
from PIL import Image
from scipy import ndimage

B = os.path.dirname(os.path.abspath(__file__)) + '/..'
img = np.array(Image.open(B + '/src/cp4space/full/40_cipher40.png').convert('RGB')).astype(int)
# vertices (A, B, C) of each panel, measured from the drawing (pixels; y downwards)
TRI = {1: ((212.3, 10.7), (6.7, 205), (278.3, 205)), 2: ((523.3, 10.7), (317.3, 205.7), (590, 205.7)),
       3: ((834.3, 10.7), (629, 205.7), (901.7, 205.7)), 4: ((1145.7, 10.7), (940, 205.7), (1212.3, 205.7)),
       5: ((292.3, 239), (86.7, 434.3), (359.3, 434.3)), 6: ((603.3, 239), (397.7, 434.3), (670, 434.3)),
       7: ((914.3, 239), (708.3, 434.3), (980.7, 434.3))}


def points(A, B_, C):
    A, B_, C = map(np.array, (A, B_, C))
    a = np.linalg.norm(B_-C); b = np.linalg.norm(C-A); c = np.linalg.norm(A-B_)
    SA = (b*b+c*c-a*a)/2; SB = (c*c+a*a-b*b)/2; SC = (a*a+b*b-c*c)/2
    bary = lambda u, v, w: (u*A + v*B_ + w*C) / (u+v+w)
    O = bary(a*a*SA, b*b*SB, c*c*SC); H = bary(SB*SC, SC*SA, SA*SB)
    return {'A': A, 'B': B_, 'C': C,
            'D': bary(0, SC, SB), 'E': bary(SC, 0, SA), 'F': bary(SB, SA, 0),   # feet of altitudes
            'G': bary(1, 1, 1), 'H': H, 'I': bary(a, b, c), 'O': O,
            'S': bary(b+c, c+a, a+b),                                          # Spieker centre
            'T': (O+H)/2}                                                       # nine-point centre


def panel_of(x, y):
    return min(TRI, key=lambda k: np.linalg.norm(np.mean(TRI[k], axis=0) - (x, y)))


r, g, b = img[:, :, 0], img[:, :, 1], img[:, :, 2]
blue = (b > 150) & (r < 120) & (g < 120)
lab, n = ndimage.label(ndimage.binary_dilation(blue, iterations=3))
rings = []
for i, o in enumerate(ndimage.find_objects(lab)):
    m = (lab[o] == i+1) & blue[o]
    if m.sum() < 30:
        continue  # anti-aliased label letters
    w = o[1].stop - o[1].start - 6
    h = o[0].stop - o[0].start - 6
    cx = (o[1].start + o[1].stop - 1) / 2; cy = (o[0].start + o[0].stop - 1) / 2
    if w > 1.5*h:                      # two touching single rings side by side (panel 6)
        rings += [(cx - w/4, cy, 1), (cx + w/4, cy, 1)]
    else:
        rings.append((cx, cy, 2 if w >= 16 else 1))
letters = {k: [] for k in TRI}
for cx, cy, mult in rings:
    k = panel_of(cx, cy)
    pts = points(*TRI[k])
    name, d = min(((nm, np.linalg.norm(p - (cx, cy))) for nm, p in pts.items()), key=lambda t: t[1])
    letters[k] += [name]*mult
    print('panel %d ring at (%.1f, %.1f) x%d -> %s (%.1f px)' % (k, cx, cy, mult, name, d))
groups = [''.join(sorted(letters[k])) for k in sorted(letters)]
print('letters per panel:', groups)
# each panel's three letters unscrambled into the running text
READ = ['THE', 'ACC', 'ESS', 'COD', 'EIS', 'GOT', 'HIC']
assert all(sorted(rd) == sorted(gp) for rd, gp in zip(READ, groups))
plain = 'THE ACCESS CODE IS GOTHIC'
print(plain)
open(B + '/results/40_plain.txt', 'w').write(
    'Cipher 40 Leversha\'s paradise\nringed points per panel (multisets): ' + ' '.join(groups) +
    '\nnotation: A,B,C vertices; D,E,F altitude feet; G centroid; H orthocentre; I incentre; O circumcentre; '
    'S Spieker centre; T nine-point centre\npanels read in order: ' + ' '.join(READ) + '\n' + plain + '\nPASSWORD: gothic\n')
