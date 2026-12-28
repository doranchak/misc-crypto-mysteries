# Full-page clean reconstruction from per-line LASSO atoms (strength-normalised, threshold).
import sys, json
from PIL import Image, ImageDraw
res = json.load(open(sys.argv[1])); out = sys.argv[2]; thr = float(sys.argv[3]) if len(sys.argv) > 3 else 0.45
Z = 12; s = 5.4
NORM = {'T':0.5,'B':0.45,'M':0.45,'V':0.55,'D':1.0,'U':1.0,'Pb+':0.75,'Pb':0.75,'Pt':0.95,'Pt-':0.6,'Pm':0.95}
DOTY = {'Pt-': -0.6, 'Pt': 0.0, 'Pm': s/2, 'Pb': s, 'Pb+': s+0.6}
im = Image.new('RGB', (140*Z, 78*Z), (250, 250, 246)); dr = ImageDraw.Draw(im)
P = lambda x, y: (x*Z, y*Z)
for li, atoms in res.items():
    for a in atoms:
        t = a['t']; x = a['x']; Y = a['y']; c = a['c']/NORM.get(t, 1)
        if c < thr: continue
        col = (0, 0, 0) if c >= 0.7 else (150, 150, 150)
        W = int(Z*0.4)
        if t == 'T': dr.line([P(x, Y), P(x+s, Y)], fill=col, width=W)
        elif t == 'M': dr.line([P(x, Y+s/2), P(x+s, Y+s/2)], fill=col, width=W)
        elif t == 'B': dr.line([P(x, Y+s), P(x+s, Y+s)], fill=col, width=W)
        elif t == 'V': dr.line([P(x, Y), P(x, Y+s)], fill=col, width=W)
        elif t == 'D': dr.line([P(x, Y), P(x+s, Y+s)], fill=col, width=W)
        elif t == 'U': dr.line([P(x, Y+s), P(x+s, Y)], fill=col, width=W)
        else:
            X, YY = P(x, Y+DOTY[t]); R = Z*0.7
            dr.ellipse([X-R, YY-R, X+R, YY+R], fill=col)
for X in range(0, 140, 10):
    dr.line([(X*Z, 0), (X*Z, 6)], fill=(0, 0, 255)); dr.text((X*Z+2, 0), str(X), fill=(0, 0, 255))
im.save(out)
