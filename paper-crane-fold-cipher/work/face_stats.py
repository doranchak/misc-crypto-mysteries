"""Per-face ink statistics of the puzzle image over the crane CP faces, for the
8 ways of laying the CP on the square. usage: face_stats.py state.json puzzle.png out.png"""
import sys, json
import numpy as np, cv2
st = json.load(open(sys.argv[1])); img = cv2.imread(sys.argv[2], 0)
verts = st['verts']; faces = st['faces']
TF = {'id': lambda x, y: (x, y), 'fx': lambda x, y: (1 - x, y), 'fy': lambda x, y: (x, 1 - y),
      'rot90': lambda x, y: (1 - y, x), 'rot180': lambda x, y: (1 - x, 1 - y), 'rot270': lambda x, y: (y, 1 - x),
      'tr': lambda x, y: (y, x), 'atr': lambda x, y: (1 - y, 1 - x)}
TOP = [10, 13, 14, 23, 25, 26, 30, 39, 45]; BOT = [3, 5, 7, 17, 19, 21, 31, 37, 49]
ink = (img[500:2500, 500:2500] < 128)
# fill: black polygons are filled; outlines are thin. Use a mild opening to keep only filled areas.
filled = cv2.morphologyEx(ink.astype(np.uint8), cv2.MORPH_OPEN, np.ones((25, 25), np.uint8)).astype(bool)
res = {}
for name, tf in TF.items():
    fr = []
    for f in faces:
        pts = np.array([tf(*verts[v]) for v in f]) * 2000
        m = np.zeros((2000, 2000), np.uint8); cv2.fillPoly(m, [pts.astype(np.int32)], 1)
        m = cv2.erode(m, np.ones((9, 9), np.uint8)).astype(bool)
        fr.append(filled[m].mean() if m.sum() else 0)
    fr = np.array(fr)
    vis = TOP + BOT
    hid = [i for i in range(len(faces)) if i not in vis]
    res[name] = fr
    print(f'{name:7s} vis-top black {fr[TOP].mean():.2f} vis-bot {fr[BOT].mean():.2f} hidden {fr[hid].mean():.2f}')
# draw CP with face ids and black fraction for 'id'
fr = res['id']
can = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)[500:2500, 500:2500].copy()
can = (can * 0.35 + 165).astype(np.uint8)
for i, f in enumerate(faces):
    pts = (np.array([verts[v] for v in f]) * 2000).astype(np.int32)
    col = (0, 0, 255) if i in TOP else (255, 0, 0) if i in BOT else (0, 150, 0)
    cv2.polylines(can, [pts], True, (0, 120, 0), 3)
    c = pts.mean(0).astype(int)
    cv2.putText(can, f'{i}', (c[0] - 20, c[1] + 10), cv2.FONT_HERSHEY_SIMPLEX, 1.1, col, 3)
cv2.imwrite(sys.argv[3], cv2.resize(can, (1100, 1100)))
print('id per-face black fraction:', {i: round(float(x), 2) for i, x in enumerate(fr)})
