"""Find bounding boxes of the 126 letter groups in the photo (for the hover overlay).
Usage: /opt/homebrew/bin/python3.11 -I work/group_boxes.py src/lmzqstww19uc1.jpeg results/group_boxes.json"""
import sys, json
import cv2, numpy as np
img = cv2.imread(sys.argv[1], cv2.IMREAD_GRAYSCALE)
H, W = img.shape
# adaptive threshold: ink is dark
bw = cv2.adaptiveThreshold(img, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 151, 40)
n, lab, stats, cent = cv2.connectedComponentsWithStats(bw, 8)
comps = []
for i in range(1, n):
    x, y, w, h, a = stats[i]
    if a < 400 or h < 60 or h > 400 or w > 600: continue   # drop specks and folds
    if y < 300 or y > 3100: continue
    comps.append((x, y, w, h))
print('components', len(comps))
# cluster into lines by vertical centre
comps.sort(key=lambda c: c[1] + c[3] / 2)
lines = []
for c in comps:
    cy = c[1] + c[3] / 2
    if lines and abs(cy - lines[-1]['cy']) < 90:
        lines[-1]['c'].append(c); lines[-1]['cy'] = np.mean([d[1] + d[3] / 2 for d in lines[-1]['c']])
    else:
        lines.append({'cy': cy, 'c': [c]})
print('lines', len(lines), [len(l['c']) for l in lines])
json.dump([[list(map(int, c)) for c in sorted(l['c'])] for l in lines], open(sys.argv[2], 'w'))
