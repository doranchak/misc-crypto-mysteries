"""Segment the rune photo into one box per token of work/transcript.py (lines are known bands)."""
import sys, json
sys.path.insert(0, sys.argv[3])
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from transcript import TOKENS
im = Image.open(sys.argv[1]).convert('RGB')
a = np.array(im).astype(int)
gray = a.mean(2)
red = (a[...,0]-a[...,2]) > 45
bands=[(643, 846), (1059, 1240), (1332, 1514), (1613, 1783), (1894, 2065), (2167, 2343), (2459, 2626), (2746, 2931), (3034, 3224), (3326, 3488)]
X0 = 185
out=[]
for li,(y0,y1) in enumerate(bands):
    Y0, Y1 = y0-40, y1+40
    sub = gray[Y0:Y1, X0:2950]
    bg = np.median(sub)
    ink = (sub < 0.40*bg) & ~red[Y0:Y1, X0:2950]
    lab, n = ndi.label(ndi.binary_dilation(ink, iterations=1))
    objs = ndi.find_objects(lab)
    boxes=[]
    for i,sl in enumerate(objs):
        area = (lab[sl]==i+1).sum()
        if area < 80: continue
        boxes.append([sl[1].start+X0, sl[0].start+Y0, sl[1].stop+X0, sl[0].stop+Y0])
    boxes.sort()
    merged=[]
    for bx in boxes:
        if merged:
            m=merged[-1]
            ov = min(bx[2],m[2]) - max(bx[0],m[0])
            if ov > 0.4*min(bx[2]-bx[0], m[2]-m[0]):
                merged[-1]=[min(m[0],bx[0]),min(m[1],bx[1]),max(m[2],bx[2]),max(m[3],bx[3])]; continue
        merged.append(bx)
    exp = len(TOKENS[li])
    while len(merged) < exp:
        k = max(range(len(merged)), key=lambda i: merged[i][2]-merged[i][0])
        b = merged[k]
        colink = ink[b[1]-Y0:b[3]-Y0, b[0]-X0:b[2]-X0].sum(0)
        w = b[2]-b[0]; lo, hi = int(w*0.25), int(w*0.75)
        c = lo + int(np.argmin(colink[lo:hi]))
        merged[k:k+1] = [[b[0], b[1], b[0]+c, b[3]], [b[0]+c, b[1], b[2], b[3]]]
    print(li+1, 'boxes', len(merged), 'expected', exp)
    out.append(merged)
json.dump(out, open(sys.argv[2],'w'))
