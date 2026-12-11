# Per-frame motion analysis of the scrolling video: phase correlation between consecutive frames
# and line pitch (row-profile autocorrelation) to detect zoom changes.
import cv2, numpy as np, sys, json
vid, out = sys.argv[1], sys.argv[2]
cap = cv2.VideoCapture(vid)
prev = None; rows = []
i = 0
while True:
    ok, fr = cap.read()
    if not ok: break
    g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    small = cv2.resize(g, (g.shape[1]//2, g.shape[0]//2))
    prof = g.mean(axis=1); prof = prof - prof.mean()
    ac = np.correlate(prof, prof, 'full')[len(prof)-1:]
    pitch = int(np.argmax(ac[30:120]) + 30)
    colprof = (g > 80).mean(axis=0)
    xs = np.where(colprof > 0.01)[0]
    x0, x1 = (int(xs[0]), int(xs[-1])) if len(xs) else (-1, -1)
    if prev is not None:
        (dx, dy), resp = cv2.phaseCorrelate(prev, small)
    else:
        dx = dy = resp = 0.0
    rows.append(dict(i=i, dx=float(dx)*2, dy=float(dy)*2, resp=float(resp), pitch=pitch, x0=x0, x1=x1, mean=float(g.mean())))
    prev = small; i += 1
json.dump(rows, open(out, 'w'))
print('frames', i)
