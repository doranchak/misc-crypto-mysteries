# Segment pencil glyphs line by line in the 180-degree-rotated photo.
import sys, json
import numpy as np, cv2
from PIL import Image
im = np.asarray(Image.open('img/rotated180.jpg').convert('RGB')).astype(np.int16)
g = im.mean(2)
# local background normalisation
bg = cv2.GaussianBlur(g.astype(np.float32), (0,0), 25)
d = bg - g                       # darkness relative to local paper
pencil = (d > 38).astype(np.uint8)
dark = (g < 55).astype(np.uint8)    # printed ink is near-black
dark = cv2.dilate(dark, np.ones((9,9),np.uint8))
pencil[dark>0] = 0
pencil = cv2.morphologyEx(pencil, cv2.MORPH_OPEN, np.ones((3,3),np.uint8))
n, lab, st, cen = cv2.connectedComponentsWithStats(pencil, 8)
comps = []
for i in range(1, n):
    x,y,w,h,a = st[i]
    if a < 60: continue
    comps.append((int(x),int(y),int(w),int(h),int(a)))
json.dump(comps, open('results/components.json','w'))
print(len(comps))
