# Segment native 640x430 image into lines and glyphs; print glyph boxes and ASCII art of a few
import sys, json, numpy as np
from PIL import Image
a = np.array(Image.open(sys.argv[1])) == 0
H, W = a.shape
body = a[:, :630]
rows = body.sum(1)
bands=[]; inb=False
for y in range(H):
    if rows[y]>0 and not inb: y0=y; inb=True
    elif rows[y]==0 and inb: bands.append((y0,y)); inb=False
if inb: bands.append((y0,H))
out=[]
for (y0,y1) in bands:
    cols = body[y0:y1].sum(0)
    segs=[]; inb=False
    for x in range(630):
        if cols[x]>0 and not inb: x0=x; inb=True
        elif cols[x]==0 and inb: segs.append((x0,x)); inb=False
    if inb: segs.append((x0,630))
    out.append({'y0':y0,'y1':y1,'segs':segs})
    print((y0,y1), len(segs), [s for s in segs][:12])
json.dump(out, open(sys.argv[2],'w'))
