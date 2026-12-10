import sys, json, cv2, numpy as np
ROOT, S = sys.argv[1], sys.argv[2]
want = sys.argv[3:]
B = json.load(open(ROOT + '/work/boxes.json'))
im = cv2.imread(ROOT + '/data/8rvLDxz.jpg', 0).astype(np.float32)
bg = cv2.GaussianBlur(cv2.dilate(cv2.GaussianBlur(im, (0, 0), 1), np.ones((11, 11))), (0, 0), 12)
r = cv2.GaussianBlur(im, (0, 0), 0.8) / bg
r = (np.clip((r - 0.55) / (0.98 - 0.55), 0, 1) * 255).astype(np.uint8)
for lid, L in B.items():
    if want and lid not in want: continue
    yc = L['yc']; bx = L['boxes']
    x0 = min(b['box'][0] for b in bx) - 12; x1 = max(b['box'][2] for b in bx) + 12
    s = float(__import__('os').environ.get('OVS','2.0'))
    c = cv2.cvtColor(cv2.resize(r[yc - 42:yc + 26, x0:x1], None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC), cv2.COLOR_GRAY2BGR)
    c = np.vstack([c, np.full((26, c.shape[1], 3), 255, np.uint8)])
    for k, b in enumerate(bx):
        col = [(0, 0, 230), (200, 0, 0), (0, 140, 0)][k % 3]
        a0, b0, a1, b1 = b['box']
        cv2.rectangle(c, (int((a0 - x0) * s), int((b0 - yc + 42) * s)), (int((a1 - x0) * s), int((b1 - yc + 42) * s)), col, 1)
        cv2.putText(c, b['ch'] + str(k), (int(((a0 + a1) / 2 - x0) * s) - 10, c.shape[0] - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.45, col, 1)
    top = np.full((22, c.shape[1], 3), 255, np.uint8)
    for x in range((x0 // 10 + 1) * 10, x1, 10):
        px = int((x - x0) * s)
        cv2.line(top, (px, 22), (px, 10 if x % 50 == 0 else 17), (0, 0, 0), 1)
        if x % 50 == 0: cv2.putText(top, str(x), (px - 15, 9), cv2.FONT_HERSHEY_SIMPLEX, 0.33, (0, 0, 0), 1)
    c = np.vstack([top, c])
    if c.shape[1] > 1500:
        h = c.shape[1] // 2
        cv2.imwrite(f'{S}/ov2_{lid}a.png', c[:, :h + 60]); cv2.imwrite(f'{S}/ov2_{lid}b.png', c[:, h - 60:])
    else:
        cv2.imwrite(f'{S}/ov2_{lid}a.png', c)
