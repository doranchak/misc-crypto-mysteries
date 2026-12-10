"""Turn the hand-measured glyph x-ranges of transcription.py into tight boxes (boxes.json).

Each range is shrunk to the ink it contains (background-flattened scan < 0.80) inside the
line band; ranges with no ink (hidden under a fold) keep a nominal box.
"""
import sys, json, cv2, numpy as np
ROOT = sys.argv[1]
sys.path.insert(0, ROOT + '/work')
from transcription import LINES

im = cv2.imread(ROOT + '/data/8rvLDxz.jpg', 0).astype(np.float32)
bg = cv2.GaussianBlur(cv2.dilate(cv2.GaussianBlur(im, (0, 0), 1), np.ones((11, 11))), (0, 0), 12)
R = cv2.GaussianBlur(im, (0, 0), 1.0) / bg
out = {}
for lid, yc, words in LINES:
    boxes = []
    for wi, w in enumerate(words):
        if isinstance(w, tuple):
            boxes.append(dict(ch=w[0], w=wi, flag='plain', box=[w[1], yc - 30, w[2], yc + 8]))
            continue
        for t in w:
            ch, x0, x1 = t[:3]; fl = t[3] if len(t) > 3 else ''
            y0, y1 = yc - 36, yc + 20
            ink = (R[y0:y1, x0:x1] < 0.80).astype(np.uint8)
            ink = cv2.morphologyEx(ink, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
            n, lab, st, _ = cv2.connectedComponentsWithStats(ink, 8)
            keep = [k for k in range(1, n) if st[k][4] >= 6 and not (st[k][3] > 50 and st[k][2] < 12)]
            if keep and fl != 'f':
                xs0 = min(st[k][0] for k in keep); xs1 = max(st[k][0] + st[k][2] for k in keep)
                ys0 = min(st[k][1] for k in keep); ys1 = max(st[k][1] + st[k][3] for k in keep)
                bx = [x0 + xs0 - 2, y0 + ys0 - 2, x0 + xs1 + 2, y0 + ys1 + 2]
            else:
                bx = [x0, yc - 30, x1, yc + 8]
            boxes.append(dict(ch=ch, w=wi, flag=fl, box=[int(v) for v in bx]))
    out[lid] = dict(yc=yc, boxes=boxes)
json.dump(out, open(ROOT + '/work/boxes.json', 'w'), indent=1)
print('ok', sum(len(v['boxes']) for v in out.values()))
