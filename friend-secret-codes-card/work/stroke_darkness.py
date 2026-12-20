# Compare ink darkness of the faint marks (1a "Λ", 2b faint T, "+" above crunch)
# with normal strokes nearby.  For each box: background = 90th percentile,
# stroke = mean of the 60 darkest pixels (roughly the stroke core).
import sys
import numpy as np
from PIL import Image
im = np.asarray(Image.open(sys.argv[1]).convert('L')).astype(float)
regions = {
    '1a E (row 2)':             (755, 1425, 800, 1505),
    '1a N (row 2)':             (845, 1420, 893, 1505),
    '1a faint Λ (row 2)':       (903, 1420, 950, 1505),
    '1a S (row 2)':             (965, 1415, 1015, 1495),
    '2b T (2nd letter)':        (520, 2420, 570, 2520),
    '2b faint mark (3rd)':      (585, 2420, 630, 2520),
    '2b Y':                     (650, 2410, 700, 2500),
    '3 "+" mark above crunch':  (1590, 2265, 1640, 2310),
    '3 c of crunch':            (1600, 2310, 1650, 2370),
}
print(f'{"region":28s} {"bg":>6s} {"stroke":>7s} {"contrast":>8s}')
for name, (x0, y0, x1, y1) in regions.items():
    r = im[y0:y1, x0:x1].ravel()
    bg = np.percentile(r, 90)
    stroke = np.sort(r)[:60].mean()
    print(f'{name:28s} {bg:6.1f} {stroke:7.1f} {bg-stroke:8.1f}')
