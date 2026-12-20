# Find ink connected components in the note photo (blue + orange ink), print bboxes.
import sys, json
import numpy as np, cv2
src = sys.argv[1]; out = sys.argv[2]
im = cv2.imread(src)
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
b,g,r = [im[:,:,i].astype(int) for i in range(3)]
gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(int)
# blue ink: dark and blue-dominant; orange ink: red-dominant and saturated
blue = (gray < 110) | ((b - r > 25) & (gray < 150))
orange = (r - b > 60) & (hsv[:,:,1] > 90) & (r > 90)
ink = (blue | orange).astype(np.uint8)
# restrict to paper area (exclude dark background on edges roughly)
mask = np.zeros_like(ink); mask[700:3400, 380:2450] = 1
ink = ink * mask
ink = cv2.morphologyEx(ink, cv2.MORPH_OPEN, np.ones((3,3),np.uint8))
n, lab, stats, cent = cv2.connectedComponentsWithStats(ink, 8)
comps = []
for i in range(1, n):
    x,y,w,h,a = stats[i]
    if a < 60: continue
    col = 'orange' if orange[lab==i].mean() > 0.5 else 'blue'
    comps.append(dict(id=i, x=int(x), y=int(y), w=int(w), h=int(h), area=int(a), ink=col))
json.dump(comps, open(out,'w'), indent=0)
print(len(comps))
cv2.imwrite(out.replace('.json','_mask.png'), ink*255)
