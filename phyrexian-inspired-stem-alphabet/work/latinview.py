# Render a straightened line strip with the token name and the Latin letter under each glyph.
# Usage: python latinview.py STRIPDIR TRANS OUTDIR page line [scale]
import cv2, numpy as np, sys
SD, TR, OD, pg, ln = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5])
sc = float(sys.argv[6]) if len(sys.argv) > 6 else 1.2
K = {'c':'o','J':'l',')':'i','>':'m','L':',','|':'a','<':'n','g':'t','r':'e','\\':'b','|/':'s','k':'r','X':'d','(':'f',
     '/':'c','[':'u','|\\':'h','O':'x','/|':'g','\\|':'v','Y':'q','|_':'i','.':'.','o':'.'}
toks = []
for l in open(TR):
    p = l.split()
    if len(p) > 2 and p[0] == pg and int(p[1]) == ln:
        toks = [(q.rsplit('@', 1)[0], int(q.rsplit('@', 1)[1])) for q in p[2:]]
s = cv2.imread('%s/%s_L%02d.png' % (SD, pg, ln))
H, W = s.shape[:2]
lab = np.full((70, W, 3), 255, np.uint8)
for i, (t, x) in enumerate(toks):
    cv2.putText(lab, t, (x - 8, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 0, 0), 2)
    cv2.putText(lab, K.get(t, '?'), (x - 6, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 220), 2)
    cv2.putText(lab, str(i), (x - 6, 66), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 120, 0), 1)
full = np.vstack([s, lab])
rows = []
seg = 820
for x0 in range(0, W, 780):
    p = full[:, x0:min(W, x0 + seg)]
    if p.shape[1] < seg: p = np.hstack([p, np.full((p.shape[0], seg - p.shape[1], 3), 255, np.uint8)])
    rows.append(cv2.resize(p, None, fx=sc, fy=sc))
    if x0 + seg >= W: break
cv2.imwrite('%s/%s_%02d.png' % (OD, pg, ln), np.vstack(rows))
