import cv2, numpy as np, sys, json
path, out, dil = sys.argv[1], sys.argv[2], int(sys.argv[3])
im = cv2.imread(path); H, W = im.shape[:2]
g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
# adaptive threshold for uneven lighting
th = cv2.adaptiveThreshold(g, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 101, 35)
# remove spiral binding / edges: mask left 7% and image borders handled later
k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (dil, dil))
d = cv2.dilate(th, k)
n, lab, st, cen = cv2.connectedComponentsWithStats(d)
boxes = []
for i in range(1, n):
    x, y, w, h, a = st[i]
    if a < 4000 or w*h < 20000: continue
    boxes.append([int(x), int(y), int(w), int(h)])
boxes.sort(key=lambda b: (b[1]//300, b[0]))
vis = im.copy()
for i, (x, y, w, h) in enumerate(boxes):
    cv2.rectangle(vis, (x, y), (x+w, y+h), (0, 0, 255), 6)
    cv2.putText(vis, str(i), (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 2.2, (0, 0, 255), 6)
cv2.imwrite(out, cv2.resize(vis, None, fx=0.4, fy=0.4))
json.dump(boxes, open(out.replace('.jpg', '.json'), 'w'))
print(W, H, len(boxes))
for i, b in enumerate(boxes): print(i, b)
