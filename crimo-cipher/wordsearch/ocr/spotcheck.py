"""Random-row spot check: for every puzzle, N random rows from the puzzle-page
photo with the transcription drawn in red beside each letter."""
import pickle, random, sys, cv2, numpy as np
from extract import SCRATCH
import seg

G = {(g['k'], g['puzzle']): g for g in pickle.load(open(SCRATCH + '/cells.pkl', 'rb'))}
F = pickle.load(open(SCRATCH + '/final_grids.pkl', 'rb'))
random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
NR = int(sys.argv[2]) if len(sys.argv) > 2 else 3
W = 1240
strips = []
for pz in sorted(F):
    k = 1 if pz == 1 else pz // 2 + 1
    g = G[(k, pz)]
    im = cv2.imread(seg.WS + '/' + g['image'])
    for r in sorted(random.sample(range(g['R']), NR)):
        pos = g['pos'][r]
        p = g['pitch']
        x0 = int(pos[:, 0].min() - 0.6 * p); x1 = int(pos[:, 0].max() + 0.9 * p)
        y0 = int(pos[:, 1].min() - 0.55 * p); y1 = int(pos[:, 1].max() + 0.55 * p)
        crop = im[max(0, y0):y1, max(0, x0):x1].copy()
        sc = min(1.6, (W - 120) / crop.shape[1])
        crop = cv2.resize(crop, None, fx=sc, fy=sc, interpolation=cv2.INTER_CUBIC)
        for c in range(g['K']):
            cx, cy = g['infos'][(r, c)]['center']
            X = int((cx - max(0, x0)) * sc + 0.27 * p * sc); Y = int((cy - max(0, y0)) * sc + 0.15 * p * sc)
            cv2.putText(crop, F[pz][r][c], (X, Y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 230), 2)
        strip = np.full((crop.shape[0], W, 3), 255, np.uint8)
        strip[:, 120:120 + crop.shape[1]] = crop[:, :W - 120]
        cv2.putText(strip, 'P%d r%d' % (pz, r), (4, crop.shape[0] // 2 + 6), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 0, 0), 2)
        strips.append(strip)
out = []
cur, h = [], 0
for s in strips:
    if h + s.shape[0] > 1150 and cur:
        out.append(np.vstack(cur)); cur, h = [], 0
    cur.append(s); h += s.shape[0]
if cur:
    out.append(np.vstack(cur))
for i, o in enumerate(out):
    cv2.imwrite(SCRATCH + '/spot_%d.png' % i, o)
print(len(out), 'images')
