"""Locate each ciphertext letter in the imgur image (vtii12o.png) and measure its ink colour."""
import numpy as np, cv2, json
img = cv2.imread('src/imgur/vtii12o.png')[:, :, ::-1].astype(int)  # RGB
X0, X1, Y0, Y1 = 105, 802, 85, 725
reg = img[Y0:Y1, X0:X1]
ink = reg.sum(axis=2) < 600
def runs(p, gap=0):
    r = []; on = False
    for i, v in enumerate(p):
        if v > 0 and not on: s = i; on = True
        elif v == 0 and on: r.append([s, i]); on = False
    if on: r.append([s, len(p)])
    m = []
    for a, b in r:
        if m and a - m[-1][1] <= gap: m[-1][1] = b
        else: m.append([a, b])
    return m
bands = [(a, b) for a, b in runs(ink.sum(axis=1)) if ink[a:b].sum(axis=1).max() > 100]
assert len(bands) == 27, len(bands)
ctext = open('results/ciphertext_810.txt').read().split()
out = []
for ri, (a, b) in enumerate(bands):
    cr = runs(ink[a:b].sum(axis=0), gap=1)
    assert len(cr) == 30, (ri, len(cr))
    for ci, (c, d) in enumerate(cr):
        px = reg[a:b, c:d][ink[a:b, c:d]]
        lum = px.sum(axis=1)
        sel = px[lum <= np.percentile(lum, 40)]
        out.append({'row': ri, 'col': ci, 'pos': ri * 30 + ci + 1, 'letter': ctext[ri][ci],
                    'rgb': [round(float(v)) for v in sel.mean(axis=0)],
                    'box': [X0 + c, Y0 + a, X0 + d, Y0 + b]})
json.dump(out, open('results/letter_colors.json', 'w'))
# cluster colours
from sklearn.cluster import KMeans
X = np.array([o['rgb'] for o in out])
km = KMeans(3, n_init=10, random_state=0).fit(X)
print('centres', km.cluster_centers_.round())
lab = km.labels_
order = np.argsort(km.cluster_centers_.sum(axis=1))  # darkest first
name = {order[0]: 'D', order[1]: 'B', order[2]: 'P'}  # dark walnut, bright red, pale
seq = ''.join(name[l] for l in lab)
open('results/colour_classes.txt', 'w').write('\n'.join(seq[i:i+30] for i in range(0, 810, 30)) + '\n')
# compare with kryptools segmentation
exp = ''
for p in range(1, 811):
    if p < 82: exp += 'P'
    elif p < 244: exp += 'B'
    elif p < 487: exp += 'P'
    elif p % 2: exp += 'D'
    else: exp += 'P'
diff = [i + 1 for i in range(810) if seq[i] != exp[i]]
print('mismatches vs kryptools segmentation:', len(diff), diff[:40])
for r in range(27): print(seq[r*30:(r+1)*30])
