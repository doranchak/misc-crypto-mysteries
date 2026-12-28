"""Render transcription_v1 two ways: (1) forward model at thumbnail resolution (to compare with the
real 140x78 thumbnail), (2) a crisp clean redraw at 10x.  Uses per-line fits from results/fit_v1.json.
Usage: render_transcription.py thumb.jpg transcription.txt fit.json outdir"""
import sys, re, json, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
thumb, TR, FIT, OUT = sys.argv[1:5]
a = np.array(Image.open(thumb).convert('L')).astype(float); bg = np.median(a)
fit = json.load(open(FIT)); s, w, r = 5.4, 0.6, 0.7
SEG = {'T': ((0, 0), (1, 0)), 'B': ((0, 1), (1, 1)), 'L': ((0, 0), (0, 1)), 'R': ((1, 0), (1, 1)),
       'M': ((0, .5), (1, .5)), 'C': ((.5, 0), (.5, 1)), 'D': ((0, 0), (1, 1)), 'U': ((0, 1), (1, 0))}
lines = {}
for ln in open(TR):
    m = re.match(r'L(\d):(.*)', ln)
    if m: lines[int(m.group(1))] = [t.split('@')[0] for t in m.group(2).split() if '@' in t]
def items():
    for li, names in lines.items():
        f = fit[str(li)]; Y, dyb = f['Y'], f['dyb']
        for name, x in zip(names, f['xs']):
            yield li, name, x, Y, dyb
def doty(c, Y, dyb):
    return {'t': Y - 0.3, 'm': Y + s/2, 'b': Y + s + dyb, 'p': Y + 4.7}[c]
# (1) forward model, per-line gains
SS = 8; layers = {k: Image.new('L', (140*SS, 78*SS), 0) for k in 'odp'}
D = {k: ImageDraw.Draw(v) for k, v in layers.items()}
for li, name, x, Y, dyb in items():
    if name.startswith('.'):
        for c in name[1:]:
            cx, cy = x*SS, doty(c, Y, dyb)*SS
            D['p'].ellipse([cx-r*SS, cy-r*SS, cx+r*SS, cy+r*SS], fill=255)
    else:
        for st in name:
            (x0, y0), (x1, y1) = SEG[st]; k = 'd' if st in 'DU' else 'o'
            p, q = ((x+x0*s)*SS, (Y+y0*s)*SS), ((x+x1*s)*SS, (Y+y1*s)*SS)
            D[k].line([p, q], fill=255, width=int(round(w*SS)))
            for c in (p, q): D[k].ellipse([c[0]-w*SS/2, c[1]-w*SS/2, c[0]+w*SS/2, c[1]+w*SS/2], fill=255)
model = np.zeros((78, 140))
L = {k: gaussian_filter(np.array(v.resize((140, 78), Image.BOX)).astype(float)/255, 0.4) for k, v in layers.items()}
for li in lines:
    g = fit[str(li)]['gains']; Y = fit[str(li)]['Y']
    y0, y1 = max(0, int(Y) - 3), min(78, int(Y + s) + 4)
    model[y0:y1] = np.maximum(model[y0:y1], g[0]*L['o'][y0:y1] + g[1]*L['d'][y0:y1] + g[2]*L['p'][y0:y1])
mim = np.clip(bg * (1 - np.clip(model, 0, 1)), 0, 255).astype(np.uint8)
Image.fromarray(mim).save(f'{OUT}/model_thumb_140x78.png')
Z = 6
th = Image.open(thumb).convert('L').resize((140*Z, 78*Z), Image.NEAREST)
mo = Image.fromarray(mim).resize((140*Z, 78*Z), Image.NEAREST)
cmp_ = Image.new('L', (140*Z, 78*Z*2 + 12), 255); cmp_.paste(th, (0, 0)); cmp_.paste(mo, (0, 78*Z + 12))
cmp_.save(f'{OUT}/thumb_vs_model_x6.png')
# (2) crisp redraw
Z = 10; im = Image.new('RGB', (140*Z, 78*Z), (252, 252, 248)); dr = ImageDraw.Draw(im)
for li, name, x, Y, dyb in items():
    if name.startswith('.'):
        for c in name[1:]:
            cx, cy = x*Z, doty(c, Y, dyb)*Z; R = 0.75*Z
            dr.ellipse([cx-R, cy-R, cx+R, cy+R], fill=(30, 30, 30) if c != 'p' else (180, 40, 40))
    else:
        for st in name:
            (x0, y0), (x1, y1) = SEG[st]
            dr.line([((x+x0*s)*Z, (Y+y0*s)*Z), ((x+x1*s)*Z, (Y+y1*s)*Z)], fill=(30, 30, 30), width=int(0.6*Z))
im.save(f'{OUT}/reconstruction_v1_x10.png')
print('ok')
