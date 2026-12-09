"""Find ink components in the text area of the notebook photo and draw numbered boxes."""
import sys, json
import cv2, numpy as np
im = cv2.imread(sys.argv[1])
g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
th = cv2.adaptiveThreshold(g, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 31, 12)
x0, y0, x1, y1 = map(int, sys.argv[2].split(','))
roi = np.zeros_like(th); roi[y0:y1, x0:x1] = th[y0:y1, x0:x1]
n, lab, st, cen = cv2.connectedComponentsWithStats(roi, 8)
boxes = [tuple(int(v) for v in st[i][:4]) for i in range(1, n) if st[i][4] >= int(sys.argv[3])]
boxes.sort(key=lambda b: (b[1] // 40, b[0]))
vis = im.copy()
for i, (x, y, w, h) in enumerate(boxes):
    cv2.rectangle(vis, (x, y), (x + w, y + h), (0, 0, 255), 1)
    cv2.putText(vis, str(i), (x, y - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 0, 0), 1)
cv2.imwrite(sys.argv[4], vis[y0 - 10:y1 + 10, x0 - 10:x1 + 10])
json.dump(boxes, open(sys.argv[5], 'w'))
for i, b in enumerate(boxes): print(i, b)
