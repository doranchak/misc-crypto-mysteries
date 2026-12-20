# Segment the page into ink components, assign them to 27 text lines,
# and group overlapping components into glyph units.
import sys, json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
im = Image.open(sys.argv[1]).convert('RGB')
a = np.asarray(im).astype(float)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
lum = a.mean(2)
bg = ndi.median_filter(lum[::4, ::4], size=31)
bg = np.kron(bg, np.ones((4, 4)))[:lum.shape[0], :lum.shape[1]]
ink = ((bg - lum) > 42) & ((b - g) > 10)
ink[:, :430] = False; ink[:, 2930:] = False; ink[:380] = False
ink = ndi.binary_closing(ndi.binary_opening(ink, iterations=1), iterations=2)
# remove the paper crease: long near-vertical runs (taller than any glyph)
crease = ndi.binary_opening(ndi.binary_dilation(ink, structure=np.ones((1, 3))), structure=np.ones((230, 1)))
crease = ndi.binary_dilation(crease, structure=np.ones((1, 7)))
ink = ink & ~crease
lab, n = ndi.label(ink, structure=np.ones((3, 3)))
objs = ndi.find_objects(lab)
areas = ndi.sum(ink, lab, range(1, n + 1))
comps = []
for i, sl in enumerate(objs):
    if areas[i] < 60: continue
    y0, y1 = sl[0].start, sl[0].stop; x0, x1 = sl[1].start, sl[1].stop
    if (y1 - y0) > 200 or (x1 - x0) > 300: continue  # fold line / shadows
    comps.append(dict(id=i + 1, x0=x0, x1=x1, y0=y0, y1=y1, cx=(x0 + x1) / 2, cy=(y0 + y1) / 2, area=int(areas[i])))
pk = json.load(open(sys.argv[2]))
L = pk["430-1080"]; R = pk["2230-2900"]
tracks = [np.array([0.0, (R[i] - L[i]) / (2565 - 755), L[i] - (R[i] - L[i]) * 755 / (2565 - 755)]) for i in range(27)]
def ty(t, x): return t[0] * x * x + t[1] * x + t[2]
for it in range(6):
    for c in comps:
        d = [abs(c['cy'] - ty(t, c['cx'])) for t in tracks]
        c['line'] = int(np.argmin(d)); c['dist'] = float(min(d))
    for k in range(27):
        cs = [c for c in comps if c['line'] == k and c['area'] > 300]
        if len(cs) > 8:
            X = np.array([c['cx'] for c in cs]); Y = np.array([c['cy'] for c in cs])
            deg = 2 if it > 1 else 1
            p = np.polyfit(X, Y, deg)
            tracks[k] = np.r_[np.zeros(3 - len(p)), p]
# group components in each line into units by x-overlap
units = []
for k in range(27):
    cs = sorted([c for c in comps if c['line'] == k], key=lambda c: c['x0'])
    cur = None
    for c in cs:
        if cur and c['x0'] <= cur['x1'] - 6:
            cur['x1'] = max(cur['x1'], c['x1']); cur['y0'] = min(cur['y0'], c['y0']); cur['y1'] = max(cur['y1'], c['y1']); cur['comps'].append(c['id']); cur['area'] += c['area']
        else:
            if cur: units.append(cur)
            cur = dict(line=k, x0=c['x0'], x1=c['x1'], y0=c['y0'], y1=c['y1'], comps=[c['id']], area=c['area'])
    if cur: units.append(cur)
units = [u for u in units if u['area'] > 250]
for k in range(27):
    us = [u for u in units if u['line'] == k]
    for j, u in enumerate(us): u['idx'] = j
print('components', len(comps), 'units', len(units))
print('per line', [len([u for u in units if u['line'] == k]) for k in range(27)])
json.dump(dict(units=units, tracks=[list(map(float, t)) for t in tracks]), open(sys.argv[3], 'w'))
pass  # label array not saved (48 MB)
