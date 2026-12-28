"""Segment the 28 handwritten lines of the 1080x1440 image into word boxes.
Ink mask = darker than local background; each line band is assigned by nearest line centre;
words = runs of ink columns separated by gaps >= GAP px. Output results/word_boxes.json."""
import sys, json, numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter, label, find_objects
img = sys.argv[1]; trans = sys.argv[2]; out = sys.argv[3]
im = np.asarray(Image.open(img).convert('L')).astype(float)
bg = uniform_filter(im, 41)
ink = (bg - im) > 38
ink[:, :150] = False; ink[:, 1000:] = False
ink[:275, :] = False   # drop "Ignore This" heading
ink[1395:, :] = False
C = [299,333,380,423,460,496,534,576,623,666,709,746,795,841,882,924,964,1000,1041,1080,1119,1160,1194,1230,1261,1302,1328,1361]
lines = [l.split() for l in open(trans, encoding='utf-8') if l.strip() and not l.startswith('#')]
assert len(lines) == len(C)
# connected components -> assign each to nearest line by centroid row
lab, n = label(ink)
objs = find_objects(lab)
comps = [[] for _ in C]
for i, sl in enumerate(objs):
    ys, xs = sl
    sz = (lab[sl] == i+1).sum()
    if sz < 6: continue
    cy = (lab[sl] == i+1).nonzero()[0].mean() + ys.start
    k = int(np.argmin([abs(cy-c) for c in C]))
    if abs(cy - C[k]) > 30: continue
    comps[k].append((xs.start, xs.stop, ys.start, ys.stop, i+1))
res = []
for k, cs in enumerate(comps):
    cs.sort()
    want = len(lines[k])
    # merge components into words with an adaptive gap so the count matches the transcription
    best = None
    for gap in range(4, 40):
        words = []
        for c in cs:
            if words and c[0] - words[-1][1] < gap:
                w = words[-1]; words[-1] = [w[0], max(w[1], c[1]), min(w[2], c[2]), max(w[3], c[3])]
            else:
                words.append([c[0], c[1], c[2], c[3]])
        if len(words) == want:
            best = (gap, words); break
        if len(words) < want and best is None:
            best = (gap, words); break
    gap, words = best
    print(f'line {k+1:2d}: want {want:2d} got {len(words):2d} gap {gap}')
    res.append({'line': k+1, 'gap': gap, 'tokens': lines[k], 'boxes': [list(map(int, w)) for w in words]})
json.dump(res, open(out, 'w'), indent=1)

# ---- second pass: split merged boxes using the core band (x-height zone) column profile
def core_profile(k, x0, x1):
    c = C[k]
    return ink[c-11:c+9, x0:x1].sum(0)
for k, L in enumerate(res):
    want = len(L['tokens'])
    while len(L['boxes']) < want:
        best = None
        for bi, b in enumerate(L['boxes']):
            p = core_profile(k, b[0], b[1])
            # longest zero run strictly inside
            run = 0; br = (0, 0)
            for x, v in enumerate(p):
                if v == 0:
                    run += 1
                    if run > br[0] and x - run + 1 > 3: br = (run, x - run + 1)
                else: run = 0
            if br[0] and br[1] + br[0] < len(p) - 3 and (best is None or br[0] > best[0]):
                best = (br[0], bi, b[0] + br[1], b[0] + br[1] + br[0])
        if best is None: break
        _, bi, s0, s1 = best
        b = L['boxes'][bi]
        L['boxes'][bi:bi+1] = [[b[0], s0, b[2], b[3]], [s1, b[1], b[2], b[3]]]
        print(f'line {k+1}: split box {bi+1} at x={s0}..{s1}')
    # tighten vertical extents to the line's own band
    c = C[k]
    for b in L['boxes']:
        b[2], b[3] = c - 21, c + 15   # fixed band: line pitch is ~40 px
    L['n_ok'] = len(L['boxes']) == want
json.dump(res, open(out, 'w'), indent=1)
print('mismatched lines:', [L['line'] for L in res if not L['n_ok']])

# ---- manual fixes (line 4's "JThh" descender touches line 5's last word, so the automatic split failed)
FIX = {(4, 8): (833, 922), (5, 7): (730, 863), (5, 8): (868, 965),
       (21, 6): (803, 877), (21, 7): (880, 954)}
# lines 26-28 are crowded at the bottom of the page: x ranges read by eye from a 1.6x crop
FIX.update({(26, i+1): r for i, r in enumerate([(149,186),(204,270),(284,341),(355,416),(433,472),(498,522),(526,555),(586,645),(651,691),(716,955)])})
FIX.update({(28, i+1): r for i, r in enumerate([(149,189),(205,267),(283,351),(359,412),(414,477),(485,546),(566,638)])})
for (ln, wi), (a, b) in FIX.items():
    res[ln-1]['boxes'][wi-1][0:2] = [a, b]
json.dump(res, open(out, 'w'), indent=1)
