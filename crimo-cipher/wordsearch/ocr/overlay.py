"""Debug: draw lattice centres on an image (green = blob found, red = predicted)."""
import pickle, sys, cv2, numpy as np
from extract import SCRATCH
import seg
G = pickle.load(open(SCRATCH + '/cells.pkl', 'rb'))
k = int(sys.argv[1])
im = cv2.imread(seg.WS + '/img-%03d.jpg' % k)
for g in G:
    if g['k'] != k: continue
    for r in range(g['R']):
        for c in range(g['K']):
            x, y = g['pos'][r, c]
            col = (0, 180, 0) if g['infos'][(r, c)]['blob'] else (0, 0, 255)
            cv2.circle(im, (int(x), int(y)), 3, col, -1)
            if g['infos'][(r,c)]['empty']:
                cv2.circle(im, (int(x), int(y)), 10, (255, 0, 255), 2)
crop = sys.argv[2] if len(sys.argv) > 2 else None
if crop:
    x0, y0, x1, y1 = map(int, crop.split(','))
    im = im[y0:y1, x0:x1]
cv2.imwrite(SCRATCH + '/overlay_%03d.png' % k, im)
