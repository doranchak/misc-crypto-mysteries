import sys, numpy as np
from PIL import Image
sys.path.insert(0,'.')
im = np.asarray(Image.open('img/ccw_full.jpg').convert('RGB')).astype(int)
R,G,B = im[...,0],im[...,1],im[...,2]
gray = (R+G+B)/3
# local background via large blur
import cv2
bg = cv2.GaussianBlur(gray.astype(np.float32),(0,0),25)
dark = bg - gray
mask = (dark > 35) & (B - R < 10)   # exclude blue grid
mask[:, :700] = False
mask = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5,5),np.uint8))
Image.fromarray(mask*255).resize((1000,750)).save(sys.argv[1]+'/mask.png')
rows = mask[:, 800:3100].sum(1)
# print row bands
inb=False
for y in range(500,2300):
    if rows[y]>20 and not inb: start=y; inb=True
    elif rows[y]<=20 and inb:
        inb=False
        if y-start>30: print('band',start,y)
np.save(sys.argv[1]+'/mask.npy', mask)
