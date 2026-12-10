import sys, cv2, numpy as np
sys.path.insert(0, sys.argv[1])
import json
S = sys.argv[2]
im = cv2.imread(sys.argv[1] + '/../data/8rvLDxz.jpg', 0).astype(np.float32)
bg = cv2.GaussianBlur(cv2.dilate(cv2.GaussianBlur(im, (0, 0), 1), np.ones((11, 11))), (0, 0), 12)
r = cv2.GaussianBlur(im, (0, 0), 0.8) / bg
r = (np.clip((r - 0.55) / (0.98 - 0.55), 0, 1) * 255).astype(np.uint8)
glyphs = {}
B = json.load(open(sys.argv[1] + '/boxes.json'))
for lid, L in B.items():
    yc = L['yc']
    for b in L['boxes']:
        if b['flag'] == 'plain': continue
        x0, y0, x1, y1 = b['box']
        c = r[yc - 36:yc + 20, x0 - 2:x1 + 2]
        glyphs.setdefault(b['ch'], []).append((lid, b['flag'], c))
H = 56 * 2
for group in sys.argv[3:]:
    rows = []
    for ch in group:
        cells = []
        for lid, fl, c in glyphs.get(ch, []):
            c2 = cv2.resize(c, (c.shape[1] * 2, H), interpolation=cv2.INTER_CUBIC)
            c2 = cv2.cvtColor(c2, cv2.COLOR_GRAY2BGR)
            cv2.putText(c2, lid[-2:] if lid[0] == '1' else 'p2' + lid[-1], (2, H - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 0, 255) if fl else (200, 0, 0), 1)
            cells.append(c2); cells.append(np.full((H, 6, 3), 255, np.uint8))
        lab = np.full((H, 30, 3), 255, np.uint8); cv2.putText(lab, ch, (6, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 2)
        row = np.hstack([lab] + cells)
        rows.append(row)
    W = max(x.shape[1] for x in rows)
    rows = [np.hstack([x, np.full((H, W - x.shape[1], 3), 255, np.uint8)]) for x in rows]
    sep = np.full((4, W, 3), 160, np.uint8)
    out = []
    for x in rows: out += [x, sep]
    cv2.imwrite(f'{S}/gal_{group}.png', np.vstack(out))
