import cv2, numpy as np
im = cv2.imread('/Users/doranchak/projects/github/misc-crypto-mysteries/jackwhitch-cipher/cipher.jpg')
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
H,S,V = cv2.split(hsv)
# sample a blue line pixel and ink pixel: print stats of dark pixels
gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
bg = cv2.medianBlur(gray, 101)
norm = cv2.divide(gray, bg, scale=255)
dark = norm < 170
print('dark count', dark.sum())
hs = H[dark]; ss = S[dark]
print('hue hist', np.histogram(hs, bins=[0,20,40,60,80,90,100,110,120,140,180])[0])
print('sat pcts', np.percentile(ss,[5,25,50,75,95]))
# ink: dark and (hue not in blue band or low saturation)
blue = (H>85)&(H<130)&(S>60)
ink = ((norm<150) & ~blue).astype(np.uint8)*255
# remove thin ruled-line remnants: open with small kernel then remove horizontal long thin comps
ink = cv2.morphologyEx(ink, cv2.MORPH_CLOSE, np.ones((3,3),np.uint8))
cv2.imwrite('ink2.png', ink)
crop = ink[520:2900,150:3000]
cv2.imwrite('ink2_crop.png', crop)
