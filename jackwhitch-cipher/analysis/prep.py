import cv2, numpy as np
from skimage.morphology import skeletonize
ink = cv2.imread('ink2.png',0)
crop = ink[520:2900,150:3000]
disp = cv2.resize(crop,(2100,1754),interpolation=cv2.INTER_AREA)
_,disp = cv2.threshold(disp,110,255,cv2.THRESH_BINARY)
# remove thin remnants of ruled lines
k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3))
op = cv2.morphologyEx(disp, cv2.MORPH_OPEN, k)
# remove small components
n,lab,stats,_ = cv2.connectedComponentsWithStats(op)
clean = np.zeros_like(op)
for i in range(1,n):
    if stats[i,4] >= 40: clean[lab==i]=255
# remove the red margin line at far left (x<40)
clean[:, :45] = 0
cv2.imwrite('clean.png', clean)
sk = skeletonize(clean>0).astype(np.uint8)*255
cv2.imwrite('skel.png', sk)
print(clean.shape, (clean>0).sum(), (sk>0).sum())
