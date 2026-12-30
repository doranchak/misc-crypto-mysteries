# Glyph boxes from ink.npy (written by seg.py) -> bx.npy + boxes.png. Usage: python3.11 -I boxes.py
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw
import os; W=os.path.dirname(os.path.abspath(__file__))+'/'
ink=np.load(W+'ink.npy')
ink[:190,:]=False  # drop browser chrome
lab,n=ndi.label(ink,structure=np.ones((3,3)))
objs=ndi.find_objects(lab)
keep=np.zeros_like(ink)
for i,sl in enumerate(objs):
    h=sl[0].stop-sl[0].start; w=sl[1].stop-sl[1].start
    a=(lab[sl]==i+1).sum()
    if a<25: continue
    if h<=22 and w>=18: continue   # underline / separator pieces
    if w>200: continue
    keep[sl]|=(lab[sl]==i+1)
# merge strokes of one glyph
m=ndi.binary_dilation(keep,structure=np.ones((15,7)))
lab2,n2=ndi.label(m)
bx=[]
for i,sl in enumerate(ndi.find_objects(lab2)):
    y0,y1,x0,x1=sl[0].start,sl[0].stop,sl[1].start,sl[1].stop
    if (keep[sl]&(lab2[sl]==i+1)).sum()<60: continue
    bx.append((y0,y1,x0,x1))
bx.sort(key=lambda b:(b[2]>1000,b[0]//1,b[2]))
np.save(W+'bx.npy',np.array(bx))
img=Image.fromarray((keep*255).astype(np.uint8)).convert('RGB'); d=ImageDraw.Draw(img)
for k,(y0,y1,x0,x1) in enumerate(bx):
    d.rectangle((x0,y0,x1,y1),outline=(255,0,0)); d.text((x0,y0-12),str(k),fill=(0,255,0))
img.save(W+'boxes.png')
print(len(bx))
for k,b in enumerate(bx): print(k,b)
