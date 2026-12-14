"""Find ink connected components in the source photo and group them per text line.
Usage: python3.11 -I components.py IMG OUTJSON"""
import sys, json
import numpy as np
from PIL import Image
import cv2

img = np.asarray(Image.open(sys.argv[1]).convert('L')).astype(np.uint8)
H, W = img.shape
# local background normalisation
bg = cv2.medianBlur(img, 61)
norm = (img.astype(float) / np.maximum(bg.astype(float), 1)) * 255
ink = (norm < 150).astype(np.uint8)
# only paper region with writing
mask = np.zeros_like(ink); mask[980:2760, 150:3120] = 1
ink &= mask
n, lab, stats, cent = cv2.connectedComponentsWithStats(ink, 8)
comps = []
for i in range(1, n):
    x, y, w, h, a = stats[i]
    if a < 60: continue
    comps.append(dict(x=int(x), y=int(y), w=int(w), h=int(h), a=int(a), cx=float(cent[i][0]), cy=float(cent[i][1])))
json.dump(comps, open(sys.argv[2], 'w'))
print(len(comps))
