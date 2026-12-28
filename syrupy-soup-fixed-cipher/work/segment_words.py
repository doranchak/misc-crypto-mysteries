# Binarize page, find ink components, group into words per line; save boxes + overview image
import cv2, numpy as np, json, sys
img = cv2.imread(sys.argv[1]); g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
# adaptive threshold (paper shading varies)
th = cv2.adaptiveThreshold(g, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 61, 25)
# remove thin ruled lines: open with small kernel keeps thick ink
k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7,7))
ink = cv2.morphologyEx(th, cv2.MORPH_OPEN, k)
cv2.imwrite(sys.argv[2], 255-ink)
n, lab, st, cen = cv2.connectedComponentsWithStats(ink, 8)
comps = [dict(id=i, x=int(st[i,0]), y=int(st[i,1]), w=int(st[i,2]), h=int(st[i,3]), a=int(st[i,4])) for i in range(1,n) if st[i,4] > 150]
json.dump(comps, open(sys.argv[3],'w'))
print(len(comps))
