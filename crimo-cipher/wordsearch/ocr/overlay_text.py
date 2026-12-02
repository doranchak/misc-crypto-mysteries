"""Spot-check: draw the transcribed letter in red beside each photographed
letter.  usage: overlay_text.py <k> <puzzle> <row0> <row1> [scale]"""
import pickle, sys, cv2
from extract import SCRATCH
import seg
G = {(g['k'], g['puzzle']): g for g in pickle.load(open(SCRATCH + '/cells.pkl', 'rb'))}
F = pickle.load(open(SCRATCH + '/final_grids.pkl', 'rb'))
k, pz, r0, r1 = map(int, sys.argv[1:5])
sc = float(sys.argv[5]) if len(sys.argv) > 5 else 2.0
g = G[(k, pz)]
im = cv2.imread(seg.WS + '/' + g['image'])
pos = g['pos']
x0 = int(pos[r0:r1 + 1, :, 0].min() - g['pitch'] * 0.6); x1 = int(pos[r0:r1 + 1, :, 0].max() + g['pitch'] * 0.8)
y0 = int(pos[r0:r1 + 1, :, 1].min() - g['pitch'] * 0.6); y1 = int(pos[r0:r1 + 1, :, 1].max() + g['pitch'] * 0.6)
crop = cv2.resize(im[y0:y1, x0:x1], None, fx=sc, fy=sc, interpolation=cv2.INTER_CUBIC)
for r in range(r0, r1 + 1):
    for c in range(g['K']):
        cx, cy = g['infos'][(r, c)]['center']
        X = int((cx - x0) * sc + g['pitch'] * 0.28 * sc); Y = int((cy - y0) * sc + g['pitch'] * 0.1 * sc)
        cv2.putText(crop, F[pz][r][c], (X, Y), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 230), 2)
cv2.imwrite(SCRATCH + '/ot_%d_%d_%d.png' % (k, pz, r0), crop)
print(SCRATCH + '/ot_%d_%d_%d.png' % (k, pz, r0))
