"""Tighten each glyph box on the ink mask and save small crops to img/glyphs/."""
import sys, os, json
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from transcription import LINES, KEY
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
im = Image.open(os.path.join(root,'img/ccw_full.jpg')).convert('RGB')
a = np.asarray(im).astype(np.float32)
gray = a.mean(2); bg = cv2.GaussianBlur(gray,(0,0),25)
ink = ((bg-gray) > 22) & ((a[...,2]-a[...,0]) < 8)
ink = cv2.morphologyEx(ink.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3,3),np.uint8))
os.makedirs(os.path.join(root,'img/glyphs'), exist_ok=True)
meta = []
for li, line in enumerate(LINES, 1):
    for gi, (cls, (x0,y0,x1,y1)) in enumerate(line, 1):
        sub = ink[y0:y1, x0:x1]
        ys, xs = np.nonzero(sub)
        if len(xs) > 30:
            # robust bounds
            bx0, bx1 = np.percentile(xs,[0.5,99.5]); by0, by1 = np.percentile(ys,[0.5,99.5])
            tx0, tx1, ty0, ty1 = x0+int(bx0)-18, x0+int(bx1)+18, y0+int(by0)-18, y0+int(by1)+18
        else:
            tx0, ty0, tx1, ty1 = x0, y0, x1, y1
        c = im.crop((tx0,ty0,tx1,ty1))
        s = 110 / c.height
        c = c.resize((max(1,int(c.width*s)), 110), Image.LANCZOS)
        fn = f'img/glyphs/L{li}_{gi:02d}.jpg'
        c.save(os.path.join(root,fn), quality=88)
        meta.append({'line':li,'pos':gi,'cls':cls,'reading':KEY[cls][0],'box':[tx0,ty0,tx1,ty1],'file':fn})
json.dump(meta, open(os.path.join(root,'results/glyphs.json'),'w'), indent=1, ensure_ascii=False)
print(len(meta),'glyphs')
