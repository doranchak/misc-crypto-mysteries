# Perspective-rectify the front of the card (corners found from a saturation mask)
import cv2, numpy as np, sys
src = sys.argv[1]; out = sys.argv[2]
im = cv2.imread(src)
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
mask = (hsv[:, :, 1] > 25).astype(np.uint8) * 255
mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((25, 25), np.uint8))
cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
c = max(cnts, key=cv2.contourArea)
ap = cv2.approxPolyDP(c, 0.02 * cv2.arcLength(c, True), True).reshape(-1, 2).astype(np.float32)
s = ap.sum(1); d = np.diff(ap, axis=1).ravel()
tl, br = ap[np.argmin(s)], ap[np.argmax(s)]
tr, bl = ap[np.argmin(d)], ap[np.argmax(d)]
print("corners", tl, tr, br, bl)
W, H = 2100, 1500
M = cv2.getPerspectiveTransform(np.float32([tl, tr, br, bl]), np.float32([[0, 0], [W, 0], [W, H], [0, H]]))
cv2.imwrite(out, cv2.warpPerspective(im, M, (W, H), flags=cv2.INTER_CUBIC))
